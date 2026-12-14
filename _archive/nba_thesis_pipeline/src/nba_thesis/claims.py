"""Mechanical checks on the claim graph, and the invalidation rule (ARCHITECTURE.md §2).

These checks establish traceability, not support: a claim can cite a real fact about the right
team and still misread it. Semantic support is the red team's call; its rulings come back in as
`seeds` to invalid(), and invalidation then flows to every downstream claim.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable
from dataclasses import dataclass

from nba_thesis.schemas.common import FactKind
from nba_thesis.schemas.packet import Packet
from nba_thesis.schemas.reasoning import Claim, ClaimBasis

TEAM_SUBJECT = re.compile(r"^[A-Z]{3}$")


@dataclass(frozen=True)
class ClaimIssue:
    claim: str
    problem: str


class ClaimGraph:
    def __init__(self, packet: Packet, claims: Iterable[Claim],
                 kb_files: Collection[str] | None = None) -> None:
        self.packet = packet
        self.kb_files = kb_files
        self.claims: dict[str, Claim] = {}
        self.issues: list[ClaimIssue] = []
        for claim in claims:
            if claim.id in self.claims:
                self.issues.append(ClaimIssue(claim.id, "duplicate claim id"))
                continue
            self.claims[claim.id] = claim
        self.dependents: dict[str, set[str]] = {cid: set() for cid in self.claims}
        for claim in self.claims.values():
            for dep in claim.depends_on:
                self.dependents.setdefault(dep, set()).add(claim.id)
        for claim in self.claims.values():
            self._check(claim)
        self._check_cycles()

    # -- checks --------------------------------------------------------------------------------

    def _flag(self, claim: Claim, problem: str) -> None:
        self.issues.append(ClaimIssue(claim.id, problem))

    def _check(self, claim: Claim) -> None:
        fact_ids = self.packet.fact_ids
        facts = []
        for ref in claim.cites:
            if ref.startswith("K:"):
                kb_file = ref[2:].split("#", 1)[0]
                if self.kb_files is not None and kb_file not in self.kb_files:
                    self._flag(claim, f"cites {ref}, but {kb_file} is not in the loaded KB")
            elif ref not in fact_ids:
                self._flag(claim, f"cites unknown fact {ref}")
            else:
                facts.append(self.packet.fact(ref))

        if claim.stage in (1, 2):
            exposed = [f.id for f in facts if f.kind is FactKind.MARKET or not f.blind_safe]
            if exposed:
                self._flag(claim, f"blind-stage claim cites market-exposed facts {exposed}")

        for dep in claim.depends_on:
            target = self.claims.get(dep)
            if target is None:
                self._flag(claim, f"depends on unknown claim {dep}")
            elif target.stage > claim.stage:
                self._flag(claim, f"stage-{claim.stage} claim depends on later stage-{target.stage} claim {dep}")

        if claim.basis is ClaimBasis.OBSERVATION and facts and not self._about_subject(claim, facts):
            self._flag(claim, f"observation about {claim.subject} cites no fact about {claim.subject}")

    @staticmethod
    def _about_subject(claim: Claim, facts: list) -> bool:
        if claim.subject == "game":
            return True
        if TEAM_SUBJECT.match(claim.subject):
            return any(f.team in (claim.subject, None) for f in facts)
        return any(f.player == claim.subject for f in facts)

    def _check_cycles(self) -> None:
        state: dict[str, int] = {}  # 1 = on the current path, 2 = done

        def visit(cid: str, path: list[str]) -> None:
            state[cid] = 1
            for dep in self.claims[cid].depends_on:
                if dep not in self.claims:
                    continue
                if state.get(dep) == 1:
                    cycle = path[path.index(dep):] + [dep]
                    for member in set(cycle):
                        self.issues.append(ClaimIssue(member, f"dependency cycle {' -> '.join(cycle)}"))
                elif dep not in state:
                    visit(dep, path + [dep])
            state[cid] = 2

        for cid in self.claims:
            if cid not in state:
                visit(cid, [cid])

    # -- invalidation --------------------------------------------------------------------------

    def descendants(self, claim_id: str) -> frozenset[str]:
        seen: set[str] = set()
        stack = [claim_id]
        while stack:
            for child in self.dependents.get(stack.pop(), ()):
                if child not in seen:
                    seen.add(child)
                    stack.append(child)
        return frozenset(seen)

    def invalid(self, seeds: Iterable[str] = ()) -> frozenset[str]:
        """Claims failing a mechanical check, plus `seeds` (e.g. premises the red team ruled
        unsupported), plus everything that depends on any of them, transitively."""
        roots = {i.claim for i in self.issues} | set(seeds)
        out = set(roots)
        for root in roots:
            out |= self.descendants(root)
        return frozenset(c for c in out if c in self.claims)

    def problems(self, claim_id: str) -> list[str]:
        return [i.problem for i in self.issues if i.claim == claim_id]
