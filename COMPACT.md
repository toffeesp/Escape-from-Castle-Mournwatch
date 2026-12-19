# Compact Handoff

## Goal
- Foundry VTT (v12–v13) module "Escape from Castle Mornwatch" (now v1.1.0): two-part adventure — Part 1 castle scene + Vault Seals puzzle macro; Part 2 five Mornwatch Wood forest encounter scenes + Lantern Glade and Forest Trail macros.

## Status
- Done 19 Dec 2026 (Part 2 — Mornwatch Wood): five new generated scene JSONs in `scenes/` — `forest-hunters-gate.json`, `forest-broken-bridge.json`, `forest-tangled-hollow.json`, `forest-lantern-glade.json`, `forest-wardens-gate.json`. Each has its own map (2200×1600; bridge 2400×1600), walls/boundary gaps, terrain, props, lights, hidden GM notes, room notes and `flags.escape-from-castle-mornwatch.forestTrail` stage data. Encounters: wolves/snare/cart; river crossings + Mossback the bridge-troll; webbing/spiders/Brina of Greymark; Lantern Glade puzzle + keeper Elowen; Hollow Warden trial/combat/parley + Warden's Gate.
- New macros: `macros/lantern-glade.js` (Fox → Owl → Stag sequence lock, salt `lanternglade`, answerHash `0x13333764`, state journal "Lantern Glade — State" under `flags.world.lanternGlade`, opens thorn gate wall flagged puzzle `lantern-glade`, GM reset relocks, `game.__lanternGladeBuild`). `macros/forest-trail.js` (progress tracker/GM tools; state journal "Forest Trail — State" under `flags.world.forestTrail`; reads forestTrail flags; reads Lantern Glade solved flag for Warden's Favor; GM can mark/reopen stage, go prev/next scene via `scene.view()`, open Warden's Gate wall, clear progress with 2-click confirm). Players get Observer on imported macros and Owner on new state journals.
- Updated `module-src/scripts/main.js`: content registry imports 6 scenes + 3 macros; dialog lists each with status; `game.castleMornwatch.import({scene, macro, replace})` accepts booleans or arrays of keys/names/files; partial failures reported and `importedVersion` only set when no errors; existing kept unless replace. `game.castleMornwatch.open()` unchanged.
- Updated `tools/build-module.mjs` (validates/copies 6 scenes + 3 macros), `tools/build_forest_scenes.py` (new builder), `.github/workflows/publish.yml` (runs both scene builders), `module-src/module.json` (version 1.1.0, description), `README.md` (Part 2 contents/macros/API/build).
- Verification: `python tools/build_forest_scenes.py` + `node tools/build-module.mjs` succeed; zip ~740 KB contains 6 scenes, 3 macros, manifest, README, main.js. Python checks: top-level schema matches castle; no duplicate IDs; walls in bounds; scene 4 door [1030,280,1170,280] flagged puzzle `lantern-glade` ds=2; scene 5 door [1020,300,1180,300] flagged `wardenGate` ds=2; trail order/chain matches; scene-4 puzzle hash matches macro `0x13333764`; notes in bounds/no overlap. Previewed maps via Pillow. Node mock-Foundry tests: Lantern Glade GM+player flows (wrong/correct/reset/gate/state/journal creation/hash), Forest Trail GM+player flows (journal creation, render content, complete/clear confirm, favor badge, gate open, go-scene, off-trail, missing journal warning), main.js import flows (create 6+3, kept on rerun, selective replace by key/name, partial failure handling, prepareScene strips ids/stats and preserves flags). Not yet imported into a real Foundry world.
- Earlier: commits 890fcaf (1.0.0), 291b4b1, 610426d (Bump to 1.0.1); origin remote `https://github.com/toffeesp/Escape-from-Castle-Mornwatch.git` configured.

## Decisions & Constraints
- Scene JSONs are generated: edit `tools/build_castle_scene.py` / `tools/build_forest_scenes.py`, never hand-edit `scenes/*.json`. Build: `python tools/build_castle_scene.py` → `python tools/build_forest_scenes.py` → `node tools/build-module.mjs`.
- `tools/build_forest_scenes.py` primitive drawing helpers (`rect`, `ellipse`, `outline`, `line`, `polygon`, `label`, `plaque`, `tablet`) return documents only — wrap calls in `self.add(...)` / `b.add(...)`; `caption()` and prop methods add themselves.
- Lantern hash/order must stay in sync: `LANTERN_ORDER`, `LANTERN_HASH` in forest builder; `CFG.answerHash`, scene `puzzle.solutionHash` (recompute with `game.__lanternGladeBuild([...])`).
- Flag scope must be `escape-from-castle-mornwatch` for map flags or `world` for macro state. Scene/macro names in `main.js` and `forest-trail.js` must match generated scene names (em dash `—`).
- Existing folder name stays "Castle Mornwatch" for backward compatibility.
- `dist/` is gitignored; workflow rebuilds it; workflow tag check still requires tag == module version.

## Key Files
- `tools/build_forest_scenes.py` — Part 2 builder (`SceneBuilder`, palettes, paths/web/tree/lantern/stone helpers, 5 `build_*` scenes, `BUILDERS`, `main`). Writes `scenes/forest-*.json`.
- `macros/lantern-glade.js` — Part 2 puzzle macro (~430 lines UI, DialogV2 + legacy Dialog fallback).
- `macros/forest-trail.js` — Part 2 tracker/GM tool macro.
- `macros/vault-seals.js` — Part 1 puzzle macro (unchanged).
- `module-src/scripts/main.js` — `SCENES`/`MACROS` registry, import dialog, console API.
- `tools/build-module.mjs` — copies `SCENE_FILES` + `MACRO_FILES`; requires all present/JSON valid.
- `module-src/module.json` — version `1.1.0`; `README.md` — Part 1 + Part 2 docs.
- `.github/workflows/publish.yml` — "Build scenes" runs both Python builders then module builder.
- Scene flags: each forest scene has `part: 2`, `version: 1`, `description`, `roomNotes`, `forestTrail`; glade also `puzzle`; extra per-scene hazard/encounter/loot/clue keys. `forestTrail` fields: `part,id,order,total,title,sceneName,subtitle,goal,read,gm,prev,next,prevLabel,nextLabel`. Scene 5 `next` is `""`, `nextLabel` "Wayfarer's Road — Part 2 complete".

## Next Steps
1. Smoke-test the real import + macros in Foundry v12/v13 (dialog checkboxes, six scenes in folder, macros ownership, Lantern Glade dialog/gate, Forest Trail scene jump/view + Warden's Gate button). Commit the Part 2 changes locally if not already committed.
2. Decide whether to publish 1.1.0: push branch, `git tag 1.1.0`, `git push origin main 1.1.0` (workflow validates tag == version and rebuilds both scene sets). Do not tag/push without user confirmation.
3. Optional polish: Part 2 scene size (~7.3 MB total JSON, zip ~0.8 MB) if repo weight matters; can trim border/dead-tree scatter; map previews are in `%TEMP%\opencode\forest_previews` (not in repo).
4. Open question: publish 1.1.0 now or after the Foundry smoke test?

## Pitfalls
- Pure drawing helpers (`rect`, `ellipse`, `outline`, `line`, `polygon`, `label`, `plaque`, `tablet`) return documents only; all call sites use `self.add(...)`/`b.add(...)`. (Accidentally auto-adding helpers once doubled drawings and produced duplicate `_id`s — caught and fixed; re-run uniqueness validation if adding scene code.)
- `macros/*.js` syntax-check with `node --check`; mock harness in `%TEMP%\opencode\test_lantern.cjs` covers Foundry APIs (journal flags, wall updates, DialogV2 element, fetch mapping). Harness is temp-only.
- `build-module.mjs` warns and writes OWNER/REPO URLs locally unless `MODULE_REPO=toffeesp/Escape-from-Castle-Mornwatch`; publish workflow sets it.
- PowerShell piping here-strings to Python/Node can mangle non-ASCII literals; use `\u2014` escapes or read from files for em dash comparisons.
- When previewing with Pillow, scene labels use real Signika/Modesto fonts + symbol fallbacks; preview font substitution hides glyphs.
