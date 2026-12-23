# Compact Handoff

## Goal
- Foundry VTT (v14+) module "Escape from Castle Mournwatch" (`escape-from-castle-mournwatch`, released 2.2.13): Part 1 castle scene + Vault Seals puzzle macro; Part 2 five Mournwatch Wood forest scenes + Lantern Glade and Forest Trail macros.
- Ruleset: D&D 2024 (5.5e), dnd5e system, party of 3–5 at level 3.

## Status (as of 23 Dec 2026)
- Module **2.2.14** released 23 Dec 2026 (tag `2.2.14`; castle scene `version` 25): Vault hint now reads "Dawn (Sun) - Dusk (Moon) - Guide (Star)" in the scene, plaque, and macro; relay `findPuzzleWall` searches all scenes. Publish result not yet verified. Needs a Replace import in existing worlds to pick up the new clue text.
- Earlier live test (2.2.13): Foundry v14.371 / dnd5e 6.1.2 cloned world, GM + player sessions. Everything below was verified live:
  - Replace import (6 scenes, 3 macros, 12 actors), Observer default ownership, NPC items and spell slots 4/2.
  - Player-run Vault Seals and Lantern Glade open their walls via the GM relay.
  - Forest Trail mark/clear/reopen persists.
- `foundry-macros` 1.0.9 (commit `a7f366a`, tag `1.0.9`): GM Apply on player Weapon Attack cards works without the GM running the macro first (card handlers armed at startup).
- Test world `mournwatch-test` (Foundry local, dnd5e 6.1.2, Player2 user) exists. Both puzzles verified live there before the 2.2.14 release.
- Not started: visual polish (per-scene lights, Part 1 castle visuals, richer props).
- Not started: full play-through (see Next Steps).
- Reports: `%TEMP%\opencode\foundry-test\TEST-REPORT.md`; server logs in the same folder.

## Decisions & Constraints
- Scene JSONs are generated. Edit `tools/build_castle_scene.py` / `tools/build_forest_scenes.py`, never `scenes/*.json`. Build: `python tools/build_castle_scene.py` → `python tools/build_forest_scenes.py` → `node tools/build-module.mjs`.
- Preserve walls, door coords/flags, puzzle/forestTrail data, notes, names, macro contracts, deterministic seeded output, and unique IDs unless coordinates are updated consistently across flags and macros.
- Flag scope: `escape-from-castle-mournwatch` for map flags, `world` for macro state. Scene and macro names in `main.js` and `forest-trail.js` must match generated names (em dash `—`). Import folder: "Castle Mournwatch".
- Lantern hash/order must stay in sync: `LANTERN_ORDER` and `LANTERN_HASH` in the forest builder, `CFG.answerHash` in `macros/lantern-glade.js`, and scene `puzzle.solutionHash` (recompute with `game.__lanternGladeBuild([...])`).
- Console API: `game.castleMournwatch` (`import`, `open`, `setPuzzleDoor`).
- `dist/` is gitignored. Publish workflow requires tag == module version. Future releases: bump `module-src/module.json`, commit, and push `main` plus the tag only after explicit user confirmation.
- `build-module.mjs` writes OWNER/REPO placeholder URLs unless `MODULE_REPO=toffeesp/Escape-from-Castle-Mournwatch` is set (the publish workflow sets it).
- Version history: 2.2.13 live-test fixes; 2.2.12 spellbook as rescue objective; 2.2.11 party start and Entrance poison trap; 2.2.10 actor items; 2.2.9 encounter actors; 2.2.8 5.5e encounters; 2.2.4–2.2.7 castle layout and publish fixes; 2.1.1 castle grid fix; 2.1.0 v14 minimum; 2.0.0 Mournwatch rename (breaking id/flag/API change); 1.1.1 pre-rename tag.

## Key Files
- `tools/build_castle_scene.py`: Part 1 builder (reference for visual density; `CENTRE_OFFSET`, `ROOM_MAP`, `poison_trap()`).
- `tools/build_forest_scenes.py`: Part 2 builder (`SceneBuilder`, palettes, `build_*`, `BUILDERS`, `main`). Writes `scenes/forest-*.json`.
- `tools/build-module.mjs`: copies `SCENE_FILES` and `MACRO_FILES`, validates JSON.
- `macros/vault-seals.js` (Part 1 puzzle), `macros/lantern-glade.js` (Part 2 puzzle, DialogV2 plus legacy fallback), `macros/forest-trail.js` (progress tracker and GM tools).
- `module-src/scripts/main.js`: `SCENES`/`MACROS` registry, import dialog, console API, GM door relay (`updatePuzzleDoor`, `DOOR_TIMEOUT_MS` 6000).
- `module-src/module.json`: `"socket": true`, `compatibility` minimum and verified `14`.
- `actors/encounters.json`: 12 NPCs/creatures with items. `docs/encounters.md`: budgets, encounter table, stat blocks.
- `.github/workflows/publish.yml`: runs both Python builders, then module builder.
- Forest scene flags: `part: 2`, `version`, `description`, `roomNotes`, `forestTrail` (`part,id,order,total,title,sceneName,subtitle,goal,read,gm,prev,next,prevLabel,nextLabel`). Glade also has `puzzle`. Scene 5 `next` is `""`.
- Castle `escape` flag: start/goal/notes/route, plus `escape.spellbook`.

## Pitfalls
- Foundry v14 deep-merges flag updates. Replace the whole value: `{ flags: { world: { forestTrail: foundry.data.operators.ForcedReplacement.create(st) } } }`. `foundry.utils._replace` and `_del` are undefined. Per-key deletion uses `new foundry.data.operators.ForcedDeletion()`.
- Players cannot update Wall documents, even on scenes they own. Puzzle door opens go through a GM client via `game.socket`. Success toasts and cards must depend on the actual `{ok}` result.
- Drawing helpers (`rect`, `ellipse`, `outline`, `line`, `polygon`, `label`, `plaque`, `tablet`) return documents only. Call sites must use `self.add(...)`/`b.add(...)`. Re-run the ID uniqueness check after adding scene code.
- Large drawing counts bloat JSON (Part 2 ~7–13 MB). Balance richness against file size.
- Existing worlds need Replace import to pick up ownership, spell slot, or actor-item changes.
- PowerShell piping can mangle non-ASCII. Use `\u2014` escapes or read from files.
- Pillow previews substitute fonts and can hide glyphs. Don't mistake that for missing labels in Foundry.
- Known v14 deprecation warnings (V1 Dialog, fog.exploration, Scene#templates, applyRollMode) are expected and not Escape defects.

## Next Steps
1. **Next task: full play-through in Foundry (not started).** Walk Castle Mournwatch in order: Magic Room → Antichamber → Crypt → secret corridor → Guard Hall/Library → Great Hall → Entrance Hall south door. Check traps, secret doors (DC 15), spellbook behavior, actor stats, token placement, and journal/read-aloud text. Then the five Part 2 scenes, Forest Trail progression, and scene transitions. Run as GM on `localhost:30000` and as player on `127.0.0.1:30000`.
2. Verify the 2.2.14 Publish workflow run and the release assets.
3. Optional: visual polish (per-scene light placement and colours, richer props, Part 1 castle visuals). Keep the constraints above.
