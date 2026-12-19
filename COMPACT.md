# Compact Handoff

## Goal
- Foundry VTT (v12–v13) module "Escape from Castle Mornwatch" v1.0.0: ships the Castle Mornwatch scene and the "Vault Seals" script macro (Seals of the Three Lights rune puzzle).
- No work was done in this session beyond inspecting the repo; next session continues development from this baseline.

## Status
- Done: single commit `890fcaf` on `main`; working tree clean. Local `dist/` build present (gitignored). No git remote is configured locally, though docs/manifest point to `github.com/toffeesp/Escape-from-Castle-Mornwatch`.
- Not started: any change since 1.0.0 (no next task specified).

## Decisions & Constraints
- `scenes/castle-mornwatch.json` (1.4 MB) is **generated** by `tools/build_castle_scene.py`; edit the Python, never the JSON directly.
- Build order: `python tools/build_castle_scene.py` → `node tools/build-module.mjs`. The module builder reads `module-src/module.json`, injects `url`/`manifest`/`download` from `MODULE_REPO` (default `OWNER/REPO`, warns), and zips `module.json`, `README.md`, `scripts/`, `scenes/`, `macros/` at zip root.
- Release workflow (`.github/workflows/publish.yml`) fails if tag ≠ `version`; install manifest URL is `.../releases/latest/download/module.json`.

## Key Files
- `module-src/module.json` — id `escape-from-castle-mornwatch`, version, compatibility, `esmodules: scripts/main.js`.
- `module-src/scripts/main.js` — `init` registers setting `importedVersion`; `ready` exposes `game.castleMornwatch.open()` / `.import({scene, macro, replace})`; active GM is prompted once per version, then `prepareScene()` strips `_id`/`_stats`, reassigns IDs, `importMacro()` fetches macro source into a script Macro.
- `macros/vault-seals.js` — self-contained IIFE macro; `CFG.answerHash = "0x63be7036"` (FNV-style hash of `vaultseals:ids`, order sun→moon→star); state in journal "Vault Seals - State" under `flags.world.vaultSeals`; `game.__vaultSealsBuild([...])` makes a new hash. Targets wall with `puzzleId: "seals-of-three-lights"` (`escape-from-castle-mornwatch` flag scope). v11–v14.
- `tools/build_castle_scene.py` — procedural scene (3d-less, walls/doors/drawings/lights/notes/flags). `SPACES` dict = room bounds; `SOLUTION = ["sun","moon","star"]`; `TRAP_FLAGS`, `SECRET_DOOR_FLAGS`, `CRYPT_DOOR_FLAGS`, `VAULT_DOOR_FLAGS`, `ROOM_NOTES`; `_stats` claims pf2e 6.0.0 / core 12.331. `random.seed(5)`.
- `tools/build-module.mjs` — packaging; prefers `tar -a` on win32, `zip` on Linux.
- `dist/escape-from-castle-mornwatch/`, `dist/release/{module.json, escape-from-castle-mornwatch.zip}` — generated artifacts.
- `README.md` — install/build/publish instructions.

## Pitfalls
- Macro state journal needs GM first run (creates journal, Owner perm); players need "Use Script Macros" and Observer on the macro.
- The hash in `CFG.answerHash` and `solutionHash` in the scene flags (`0x63be7036`) must stay in sync if the puzzle answer changes; use `game.__vaultSealsBuild`.
- Flag scopes must be `world` or module id `escape-from-castle-mornwatch` only.
- `dist/` is gitignored but the publish workflow rebuilds it from source, so don't hand-edit `dist/`.

## Next Steps
1. Ask the user what change they want (content tweak, bug fix, or new release).
2. After edits: rerun scene builder if Python changed, then module builder, and smoke-test import in Foundry if behavior changed. Commit changes.
3. Publish with the GitHub Publish action: if shipping a new version, bump `version` in `module-src/module.json`, commit, then `git tag <version>` and push the branch + tag to `github.com/toffeesp/Escape-from-Castle-Mornwatch` (triggers `.github/workflows/publish.yml`, which builds and attaches `dist/release/module.json` + `escape-from-castle-mornwatch.zip` to the release). Alternatively run the workflow manually from the Actions tab.

## Open Questions
- No remote is configured in this clone; add the `toffeesp/Escape-from-Castle-Mornwatch` remote and confirm push access before tagging a release.
