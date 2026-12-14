"""Schema rules for claims/markets, and the claim graph's mechanical checks and invalidation."""

from datetime import datetime

import pytest
from pydantic import ValidationError

from nba_thesis.claims import ClaimGraph
from nba_thesis.ingest.paste import load_paste
from nba_thesis.packet import build_packet
from nba_thesis.schemas.common import Confidence, FactKind
from nba_thesis.schemas.packet import MarketKey
from nba_thesis.schemas.reasoning import Claim, Falsifier

from conftest import EXAMPLE_PASTE

T = datetime.fromisoformat("2026-10-27T15:00:00-04:00")


@pytest.fixture
def packet(bos_packet, nyk_packet, settings, now):
    return build_packet(load_paste(EXAMPLE_PASTE, now), {"BOS": bos_packet, "NYK": nyk_packet},
                        settings, now)


def fact_id(packet, **filters):
    return next(f.id for f in packet.facts if all(getattr(f, k) == v for k, v in filters.items()))


def claim(cid, stage=1, basis="observation", subject="BOS", cites=(), depends_on=()):
    return Claim(id=cid, stage=stage, text=f"claim {cid}", basis=basis, subject=subject,
                 cites=cites, depends_on=depends_on)


# -- schema rules -------------------------------------------------------------------------------

@pytest.mark.parametrize("fields", [
    dict(market="spread", subject="BOS", side="over", line=-2.5, price=-110),
    dict(market="total", subject="BOS", side="over", line=221.5, price=-110),
    dict(market="moneyline", subject="BOS", line=1.5, price=130),
    dict(market="player_prop", subject="X", side="over", line=2.5, price=115),
    dict(market="spread", subject="BOS", line=-2.5, price=-50),
])
def test_malformed_market_keys_are_rejected(fields):
    with pytest.raises(ValidationError):
        MarketKey(game="g", book="b", quote_time=T, **fields)


def test_market_key_describe():
    key = MarketKey(game="g", market="spread", subject="BOS", line=-2.5, price=-110, book="Book",
                    quote_time=T)
    assert key.describe() == "BOS -2.5 at -110 (Book)"


@pytest.mark.parametrize("kwargs, match", [
    (dict(cites=("K:07-reasoning-discipline-and-guardrails.md#A2",)), "at least one fact"),
    (dict(cites=("F12abc",)), "fact ids or K: references"),
    (dict(cites=("F1",), depends_on=("C1",)), "itself"),
    (dict(basis="inference"), "cite facts or depend"),
])
def test_claim_shape_rules(kwargs, match):
    with pytest.raises(ValidationError, match=match):
        claim("C1", **kwargs)


def test_confidence_downgrade_and_falsifier_completeness():
    assert Confidence.HIGH.downgraded() is Confidence.MEDIUM
    assert Confidence.LOW.downgraded() is None
    assert not Falsifier(actor="NYK", action="switch", observable="").complete
    assert Falsifier(actor="a", action="b", observable="c", reversal="d").complete


# -- graph checks -------------------------------------------------------------------------------

def test_valid_graph_has_no_issues(packet):
    pace = fact_id(packet, team="BOS", kind=FactKind.STAT)
    graph = ClaimGraph(packet, [claim("C1", cites=(pace,)),
                                claim("C2", basis="inference", depends_on=("C1",),
                                      cites=("K:07-reasoning-discipline-and-guardrails.md#B2",))],
                       kb_files={"07-reasoning-discipline-and-guardrails.md"})
    assert graph.issues == [] and graph.invalid() == frozenset()


def test_unknown_fact_invalidates_its_descendants(packet):
    graph = ClaimGraph(packet, [claim("C1", cites=("F9999",)),
                                claim("C2", basis="inference", depends_on=("C1",)),
                                claim("C3", stage=3, basis="inference", depends_on=("C2",))])
    assert graph.problems("C1") == ["cites unknown fact F9999"]
    assert graph.invalid() == {"C1", "C2", "C3"}


def test_observation_must_be_about_its_subject(packet):
    bos_fact = fact_id(packet, team="BOS", kind=FactKind.STAT)
    graph = ClaimGraph(packet, [claim("C1", subject="NYK", cites=(bos_fact,))])
    assert "cites no fact about NYK" in graph.problems("C1")[0]
    tatum = fact_id(packet, player="Jayson Tatum", kind=FactKind.INJURY)
    assert ClaimGraph(packet, [claim("C2", subject="Jayson Tatum", cites=(tatum,))]).issues == []


def test_blind_stage_claim_cannot_cite_the_market(packet):
    quote = next(iter(packet.market))
    graph = ClaimGraph(packet, [claim("C1", subject="game", cites=(quote,)),
                                claim("C2", stage=3, subject="game", cites=(quote,))])
    assert "market-exposed" in graph.problems("C1")[0]
    assert graph.problems("C2") == []


def test_blind_claims_cannot_depend_on_later_stages(packet):
    f = fact_id(packet, team="BOS", kind=FactKind.STAT)
    graph = ClaimGraph(packet, [claim("C1", basis="inference", depends_on=("C2",)),
                                claim("C2", stage=3, cites=(f,))])
    assert "later stage-3 claim C2" in graph.problems("C1")[0]


def test_cycles_and_duplicates_are_flagged(packet):
    graph = ClaimGraph(packet, [claim("C1", basis="inference", depends_on=("C2",)),
                                claim("C2", basis="inference", depends_on=("C1",)),
                                claim("C2", basis="inference", depends_on=("C1",))])
    assert any("cycle" in p for p in graph.problems("C1"))
    assert "duplicate claim id" in graph.problems("C2")


def test_kb_reference_must_be_loaded(packet):
    graph = ClaimGraph(packet, [claim("C1", basis="inference",
                                      cites=("K:08-staking-and-bankroll.md#kelly",))],
                       kb_files={"07-reasoning-discipline-and-guardrails.md"})
    assert "not in the loaded KB" in graph.problems("C1")[0]


def test_red_team_seeds_flow_downstream(packet):
    f = fact_id(packet, team="BOS", kind=FactKind.STAT)
    graph = ClaimGraph(packet, [claim("C1", cites=(f,)), claim("C2", cites=(f,)),
                                claim("C3", basis="inference", depends_on=("C1", "C2")),
                                claim("C4", stage=3, basis="inference", depends_on=("C3",))])
    assert graph.invalid() == frozenset()
    assert graph.invalid(seeds={"C2"}) == {"C2", "C3", "C4"}
    assert graph.descendants("C1") == {"C3", "C4"}
