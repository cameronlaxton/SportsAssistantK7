# KBA 12 — File Freshness and Project Access

Use this guide for GPT, Claude Cowork and Antigravity sessions that share this project.
The canonical paste-ready instructions are in [KBA 11 §2](11-llm-operating-guide.md#2-custom-instructions-paste-this-in), under **SOURCE OF TRUTH AND SESSION START**.

## Freshness records

| Record | Purpose |
|---|---|
| `MANIFEST.md` at repository root | Human-readable active-file inventory: path, modification time, stated season, content as-of/review and statistical window |
| `MANIFEST.json` at repository root | Same inventory with full SHA-256 hashes, sizes, nanosecond mtimes, generation time and inventory ID |
| `nfl_prediction_engine/team_profiles/<season>/CURRENT.md` | Per-profile season, next fixture week, bye week, profile as-of, main window, provider-window caveats and Markdown/JSON integrity |
| NFL `active-release.json` | Existing publisher record binding the profile set, evidence and source manifest by hash; CURRENT.md does not replace it |
| `nba_reasoning_engine/team_profiles/<season>/MANIFEST.md` and `.json` | Written identity review dates separately from generated data windows, schedule, changes and updater state |
| `nba_reasoning_engine/data/nba/<season>/state.json` | Updater comparison state; new updates also record requested/stats/baseline/history seasons and fallback reasons |

An older NBA state file contains only `fetched_at` and team comparison data. It cannot establish
the season/window of every profile, or that a written identity was reviewed. The per-file manifest
fills that gap without pretending the old state had metadata it never recorded.

Inventories cover active KB guides, root/engine code, shared simulation code, profiles and converted
JSON, NBA generated team data/schedule/changes/state, source manifests and verification notes.
They exclude archives, raw captures and game logs, tests, temporary files, and the inventories
themselves. These exclusions prevent a session-start inventory from becoming a raw-data dump.
When a calculation uses an excluded file, add that file's metadata/hash to the session ledger.

## Regenerate after updates

From the repository root, run with the available Python interpreter:

```sh
python freshness_manifest.py
```

This fetches no data and changes no profiles or statistical files. It writes the inventory files
and NFL CURRENT.md from existing contents. It uses the standard library and the IANA timezone
database; if the interpreter lacks timezone data, install `tzdata` in that environment.

The NBA updater writes its season manifest after data/state output and refreshes repository
inventories on its normal repository run. The current NFL Week 5 publisher refreshes inventories
after the audited release has been published. Historical refresh scripts are not retrofitted.
After manual identity changes, standalone JSON conversion, or a future updater, run the command
above as the final publication step. Regeneration never makes old source facts current.

Generation detects ordinary input changes during inspection and replaces each inventory file
atomically. It is not an atomic multi-file release or a writer lock. A reader must compare the
Markdown/JSON inventory IDs and recheck the hashes of decisive inputs. A metadata-only comparison
cannot detect every replacement; prefer hashes. An inventory failure after an updater publishes
data must be reported and retried, not described as a rolled-back data update.

## Red-team review of the proposed session block

**Verdict: adopt the intent with revisions, not the literal original.**

| Original rule | Failure case | Adopted correction |
|---|---|---|
| Hardcoded Windows path and `device_list_dir` | Another app has a mapped mount, workspace tools, uploads only, or no device tool | Resolve the actual connected root and use tools exposed in the current session |
| Folder always wins | Cached injury information conflicts with a newer official report | Folder is authoritative for maintained file versions; current facts still require source verification |
| Always stage the listed NBA/NFL files | A conceptual question loads unnecessary profiles; NBA generated data and shared runtime dependencies are missing | Route by task; include NBA data files and required execution dependencies when calculating |
| Flag content-window/mtime disagreement | A current preseason profile correctly cites the prior season | Keep filesystem time and evidence time separate; evaluate suitability for the game |
| One public line per file every session | A slate request produces pages of bookkeeping | Maintain a compact ledger; show summary/exceptions by default |
| Unreachable device means stop all work | Uploaded static guidance is sufficient for a methodology question | Disclose snapshot mode; stop only conclusions requiring unavailable current evidence |
| Never write unless asked | A request to update profiles already authorizes the documented writes | Read-only analysis; scoped updater writes for an update request |
| Recheck mtimes if the session ran long | A short session races an updater, or a copied file preserves its mtime | Recheck decisive hashes/release IDs before recommendations and after known changes |
| NBA state.json likely covers it | Old state omits source season and identity review information | Preserve state and add per-file manifests; enrich future state outputs |

## Cross-platform setup

Supply KBA 11 §2 through the application's project/folder instruction mechanism. Merely placing
instructions in a README does not establish that every app automatically loads them. Avoid
platform-specific tool names in the shared block. Do not bypass app access controls.

Official documentation reviewed October 7, 2026:

- [ChatGPT projects and chats](https://learn.chatgpt.com/docs/projects): distinguishes ChatGPT projects from local projects connected to folders.
- [Claude Cowork setup](https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork): describes connected local folders and folder instructions.
- [Antigravity rules](https://www.antigravity.google/docs/rules/): documents workspace rules and activation, including AGENTS.md/GEMINI.md and modular rule files.

These are setup references, not evidence that a particular chat has access. Confirm access in
the actual session. The shared block deliberately makes no universal tool/API assumption.
