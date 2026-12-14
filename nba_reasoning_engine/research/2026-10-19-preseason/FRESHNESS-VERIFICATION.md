# Freshness inventory verification

Verified 2026-10-21T11:21:29.294238-04:00 (America/Indianapolis). The documented root `freshness_manifest.py` completed successfully on 2026-10-21. This refresh records file metadata and review dates; it does not retrieve games or current injuries.

- Root inventory ID: `83ae42a438f338bc6bbb605f12db791e58c5235298a5f467344bdf707b878523`, generated 2026-10-21T15:20:30.071226+00:00.
- NBA 2026-27 inventory ID: `35754b6773ad15dafad603279ac8d579bf65eedd43e63db18ed6b07a3bb4249a`, generated 2026-10-21T15:20:29.927881+00:00.
- All 30 profile hashes match both inventories (60 identity entries checked).
- Every profile inventory entry retains the October 19 source capture, October 21 identity review and 2025-26 regular-season historical window. The separate preseason window and data conflicts remain in the profiles and research ledger.
- All 39 protected generated/raw files retain their prebuild SHA-256 hashes.

The root command also regenerates the repository’s NFL CURRENT inventories as its documented behavior; no NFL source data or engine logic was changed. Root/season inventories exclude raw research captures by design. [The package hash record](package-manifest.json) therefore binds the authored identities, supporting tables, research provenance and verification files separately. Inventory hash agreement validates artifact consistency, not accuracy of upstream statistical disagreements.

[Profile index](../../team_profiles/2026-27/OPENING-SEASON-INDEX.md) · [Build verification](VERIFICATION.md) · [Unresolved source warnings](SOURCE-RECONCILIATION.md)
