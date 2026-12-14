"""Verify regenerated inventories and bind the dated research package by hashes."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SEASON=ROOT/'nba_reasoning_engine/team_profiles/2026-27'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
root_manifest=json.loads((ROOT/'MANIFEST.json').read_text(encoding='utf-8'))
season_manifest=json.loads((SEASON/'MANIFEST.json').read_text(encoding='utf-8'))
identities=[p for p in SEASON.glob('*.md') if '— Tactical Identity' in p.read_text(encoding='utf-8')]
assert len(identities)==30
checked=[]
for manifest,base in [(root_manifest,ROOT),(season_manifest,SEASON)]:
    entries={r['path']:r for r in manifest['files']}
    for p in identities:
        rel=p.relative_to(base).as_posix()
        row=entries[rel]
        assert row['sha256']==sha(p),(rel,'inventory hash')
        assert 'identity reviewed 2026-10-21' in row['content_as_of'],(rel,'review date')
        assert '2025-26 regular season, 82 games' in row['statistical_window'],(rel,'historical window')
        assert '2026-10-19T12:11:01-04:00' in row['content_as_of'],(rel,'source capture')
        checked.append(rel)
before=json.loads((HERE/'prebuild-hashes.json').read_text())
for rel,digest in before['preserve'].items():assert sha(ROOT/rel)==digest,rel
now=datetime.now(ZoneInfo('America/Indianapolis')).isoformat()
doc=f'''# Freshness inventory verification

Verified {now} (America/Indianapolis). The documented root `freshness_manifest.py` completed successfully on 2026-10-21. This refresh records file metadata and review dates; it does not retrieve games or current injuries.

- Root inventory ID: `{root_manifest['inventory_id']}`, generated {root_manifest['generated_at']}.
- NBA 2026-27 inventory ID: `{season_manifest['inventory_id']}`, generated {season_manifest['generated_at']}.
- All 30 profile hashes match both inventories (60 identity entries checked).
- Every profile inventory entry retains the October 19 source capture, October 21 identity review and 2025-26 regular-season historical window. The separate preseason window and data conflicts remain in the profiles and research ledger.
- All {len(before['preserve'])} protected generated/raw files retain their prebuild SHA-256 hashes.

The root command also regenerates the repository’s NFL CURRENT inventories as its documented behavior; no NFL source data or engine logic was changed. Root/season inventories exclude raw research captures by design. [The package hash record](package-manifest.json) therefore binds the authored identities, supporting tables, research provenance and verification files separately. Inventory hash agreement validates artifact consistency, not accuracy of upstream statistical disagreements.

[Profile index](../../team_profiles/2026-27/OPENING-SEASON-INDEX.md) · [Build verification](VERIFICATION.md) · [Unresolved source warnings](SOURCE-RECONCILIATION.md)
'''
(HERE/'FRESHNESS-VERIFICATION.md').write_text(doc,encoding='utf-8')
paths=identities+[SEASON/'OPENING-SEASON-INDEX.md']+list(HERE.glob('*.md'))+list(HERE.glob('*.py'))+list((HERE/'support').glob('*.csv'))
paths += [HERE/name for name in ['teams_base.json','teams_advanced.json','players_base.json','players_advanced.json','logs_P.json','logs_T.json','fetch-status.json','prebuild-hashes.json','verification-results.json','verification-initial-20261019.json']]
manifest=dict(schema_version=1,created_at=now,evidence_cutoff='2026-10-19',validation_date='2026-10-21',root_inventory_id=root_manifest['inventory_id'],season_inventory_id=season_manifest['inventory_id'],status='complete preseason preparation profiles; upstream source disagreements unresolved and marked',files=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),size_bytes=p.stat().st_size) for p in sorted(set(paths))])
(HERE/'package-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(dict(inventory_identity_entries=len(checked),protected_hashes=len(before['preserve']),package_files=len(manifest['files']),root_inventory_id=root_manifest['inventory_id'],nba_inventory_id=season_manifest['inventory_id'],verified_at=now),indent=2))
