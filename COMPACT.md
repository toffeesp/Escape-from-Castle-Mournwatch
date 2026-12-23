# Compact Handoff

## Goal
- Foundry VTT (v14+) module "Escape from Castle Mournwatch" (`escape-from-castle-mournwatch`). Part 1: castle scene and Vault Seals puzzle. Part 2: five Mournwatch Wood forest scenes, Lantern Glade puzzle, Forest Trail tracker.
- Ruleset: D&D 2024 (5.5e), dnd5e system, party of 3-5 at level 3.

## Status (as of 23 Dec 2026)
- Released: **2.2.15** (tag `2.2.15`, commit `75e25d3`). Publish run 51246691839 succeeded; release assets `escape-from-castle-mournwatch.zip` and `module.json` verified.
- Previous: 2.2.14 (tag `2.2.14`, commit `528dbce`), Publish verified.
- No unreleased module source changes. T1, T2, T3, T5, T7 shipped in 2.2.15.
- Clone test world: `mournwatch-test` copy on `http://localhost:30002` (headless server, data in `%TEMP%\opencode\foundry-clean`). GM password `clonegm`, Player2 `cloneplayer`. Live world `mournwatch-test` on port 30000 is untouched.
- Full end-to-end run completed on the clone (castle, Library, Vault, five forest scenes, Lantern Glade, Warden's Gate, Forest Trail 5 of 5). Record: `%TEMP%\opencode\foundry-test\TEST-REPORT.md`.
- Other status: `foundry-macros` 1.0.9 (commit `a7f366a`, tag `1.0.9`) fixed GM Apply on player damage cards.
- Not started: visual polish (per-scene lights, Part 1 castle visuals, richer props).

## Open Tasks
Fixes T1, T2, T3, T5, T7 were released in 2.2.15. Release needs explicit user confirmation.

### Fixes (released in 2.2.15)
- **T1 Spellbook visibility. Done, verified.** `actors/encounters.json` `"playerVisible": true` on Sentient Spellbook; `module-src/scripts/main.js` `ownershipFor(def)` gives LIMITED ownership. Player2 sees the token.
- **T2 First-solve door. Partly done.** Vault and Lantern macros store `doorOpen`, check the puzzle wall on any scene, and retry the relay once; a shut-but-solved puzzle retries on dialog open. Root cause of the original first-solve failure is still unconfirmed (did not reproduce in the full run).
- **T3 Misleading "open" text. Done.** Solved text follows the stored `doorOpen`. Only the open path was exercised; test the shut path.
- **T5 Armour class. Resolved.** Bram and Kaelith: Chain Mail 16 + Shield 2 = AC 18. README in the party source (temp `dnd5e-party-backup-bios`) corrected from 19 to 18.
- **T7 Forest Trail "Go to". Done.** Activates the scene (was `view()`, which moved only the GM). Verified: Player2 followed every scene change.

### Errors from the clone run (23 Dec 2026). Decisions recorded 23 Dec; deferred to a later release.
- Decisions: ship 2.2.15 with E-items deferred; E1 players see default icons; E4/E8 traps and hazards stay GM-run; E7 castle read-aloud drawings stay hidden.
- **E1 Missing portraits.** Player client: `Invalid Asset images/party/<slug>.png`. Portrait PNGs are not in the world; default icons used. Add the PNGs or clear the `img` paths.
- **E2 Kaelith item identifier.** Player client logs a dnd5e schema error on item `UpWUKqSiaAaVe3nN` (identifier must be a-z, 0-9, dash). GM copy has no such item and no invalid identifiers. Check with a fresh player login after re-import; if it persists, find the item source.
- **E3 Clone compendium DBs.** Server logs `Database failed to open` for `dnd5e.effects` and `dnd5e.monsterfeatures24`. The clone links the live `systems` folder, and the live server holds the LevelDB locks. Fix the test setup: copy the dnd5e system instead of linking it.
- **E4 Traps not automated.** Vault exit door (1000,1500), Entrance north door (1700,2000), Library spellbook pedestal (460,750), and forest hazards (snare, river, broken span, webbing) are text notes only. Nothing triggers when the party opens or crosses them. Decide: automate, or keep as GM-run.
- **E5 Perception not rolled.** Secret door (DC 15), trap detection (DC 15), and forest snare (DC 15) were stood in for by GM action. Decide how the party rolls.
- **E6 Combat not run.** Placed encounter tokens (wolves, Mossback, spiders, Hollow Warden) were never fought.
- **E7 Castle read-aloud hidden.** The Magic Room and Entrance Hall read-aloud drawings are `hidden: true`, so Player2 cannot see them. Forest read-aloud does reach players through the Forest Trail. Confirm the intended design and fix the drawing visibility if needed.
- **E8 Hazards not enforced by movement.** Forest river, broken span, and bridge gap are drawings only; path checks pass through them. Same as E4 for the forest.
- **E9 Spellbook route stall.** A GM move from (3451,300) stalled because the Magic Room west wall is solid except the door at y 200-300. Route waypoints must go through the door span. Not a module bug; note for any scripted route.
- **E10 PCs stack on one square.** Forest walks end all five PCs on the same exit cell. Not blocked by the engine, but visually poor. Consider spreading exit positions.
- **E11 Token refusals (earlier).** GM updates to Bram and Kaelith were silently refused until the tokens were recreated; off-grid positions appeared during player `token.move`. Not reproduced in the full run. Recheck on a fresh clone and capture the server log if it recurs.
- **E12 Puzzle first-solve door (earlier).** Same as T2; not reproduced in the full run.

### Housekeeping
- **H1 Done.** Released as 2.2.15 (commit `75e25d3`, tag `2.2.15`).
- **H2 Done.** Mock tests re-run; all pass. `test_fixes.cjs` failed because the harness did not simulate `game.scenes` iteration or register the canvas scene. Harness fixed, module code unchanged.
- **H3 Open.** Party source still outside the repo in temp `dnd5e-party-backup-bios`. Portrait PNGs are not on disk.
- **H4 Done.** 2.2.14 and 2.2.15 Publish runs succeeded; release assets verified.
- **H5 Open.** On 23 Dec, headless Chrome (port 9222) and the clone server (port 30002) were still running, along with live world port 30000. Stop the clone and Chrome processes when testing is finished. Do not stop port 30000 without asking.

## Decisions & Constraints
- Scene JSONs are generated. Edit `tools/build_castle_scene.py` or `tools/build_forest_scenes.py`, never `scenes/*.json`. Build order: `python tools/build_castle_scene.py`, `python tools/build_forest_scenes.py`, `node tools/build-module.mjs` (set `MODULE_REPO=toffeesp/Escape-from-Castle-Mournwatch`).
- Preserve walls, door coordinates and flags, puzzle and forestTrail data, notes, names, macro contracts, deterministic seeded output, and unique IDs. Update coordinates consistently across flags and macros.
- Flag scope: `escape-from-castle-mournwatch` for map flags; `world` for macro state. Scene and macro names must match the generated names exactly (em dash). Import folder: "Castle Mournwatch".
- Lantern hash and order stay in sync: `LANTERN_ORDER` and `LANTERN_HASH` in the forest builder, `CFG.answerHash` in `macros/lantern-glade.js`, and scene `puzzle.solutionHash` (recompute with `game.__lanternGladeBuild([...])`).
- Console API: `game.castleMournwatch` (`import`, `open`, `setPuzzleDoor`).
- `dist/` is gitignored. The publish workflow requires the tag to equal the module version. Release steps: bump `module-src/module.json`, commit, push `main` and the tag, only after explicit user confirmation.
- Existing worlds need a Replace import to pick up ownership, spell slot, actor item, or macro changes.

## Key Files
- `tools/build_castle_scene.py`: Part 1 builder (`CENTRE_OFFSET`, `ROOM_MAP`, `poison_trap()`).
- `tools/build_forest_scenes.py`: Part 2 builder (`SceneBuilder`, `build_*`, `BUILDERS`).
- `tools/build-module.mjs`: copies scene and macro files, validates JSON.
- `macros/vault-seals.js`, `macros/lantern-glade.js` (puzzles), `macros/forest-trail.js` (tracker and GM tools).
- `module-src/scripts/main.js`: registries, import dialog, console API, GM door relay (`updatePuzzleDoor`, `DOOR_TIMEOUT_MS` 6000).
- `module-src/module.json`: `"socket": true`, compatibility minimum and verified `14`, version `2.2.15`.
- `actors/encounters.json`: 12 NPCs and creatures with items. `docs/encounters.md`: budgets and stat blocks.
- `.github/workflows/publish.yml`: runs both Python builders, then the module builder.

## Pitfalls
- Foundry v14 deep-merges flag updates. Replace the whole value: `{ flags: { world: { forestTrail: foundry.data.operators.ForcedReplacement.create(st) } } }`. `foundry.utils._replace` and `_del` are undefined.
- Players cannot update Wall documents, even on scenes they own. Puzzle door opens go through a GM client via `game.socket`. Players can open ordinary doors (door state update accepted).
- Success toasts and cards must depend on the actual relay result and the verified wall state.
- Drawing helpers return documents only. Call sites must use `self.add(...)` or `b.add(...)`. Re-run the ID uniqueness check after editing scene code.
- Token `move` returns before the animation ends. Wait until position is stable. Waypoints must pass through door spans. GM updates to a token mid-move can be overwritten.
- PowerShell can mangle non-ASCII. Use `\u2014` escapes in JS, and write files as UTF-8.
- Known v14 deprecation warnings (V1 Dialog, fog.exploration, Scene#templates, applyRollMode) are expected and not Escape defects.
- Scene grid: castle 100 px, forest 100 px. Token size 1 = 100 px.
