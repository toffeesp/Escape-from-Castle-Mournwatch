# Compact Handoff

## Goal
- Foundry VTT (v14+) module "Escape from Castle Mournwatch" (`escape-from-castle-mournwatch`). Part 1: castle scene and Vault Seals puzzle. Part 2: five Mournwatch Wood forest scenes, Lantern Glade puzzle, Forest Trail tracker. Part 3: Greymark — Under Siege (five buildings, zombies, 12 villagers to rescue, Necrotic Shard objective), Greymark Rescue tracker, four new Part 3 actors.
- Ruleset: D&D 2024 (5.5e), dnd5e system, party of 3-5 at level 3.

## Status (as of 25 Dec 2026)
- Released: **2.3.1** (tag `2.3.1`, commit `db8d41f`; Publish run 51783541797 succeeded; assets `module.json` and `escape-from-castle-mournwatch.zip` verified). Visual overhaul of Part 3 Greymark Under Siege: millrace stream and footbridge, continuous roads and dressed-cobble square, cutaway building floors/eaves/windows/chimneys, interior partitions and furnished interiors, churchyard/gardens/fences, crash skid-ruts and siege props, two added ambient lights; 76 walls, 8 doors, 4068 drawings, 18 lights; all walls, doors, flags, notes and macro contracts preserved). Re-import the Greymark scene with Replace in existing worlds.
- Previous release: **2.3.0** (tag `2.3.0`, commit `bab1cd7`; Publish workflow created the release, assets `module.json` and `escape-from-castle-mournwatch.zip` verified with 7 scenes, 4 macros, 16 actors and Part 3 content). Part 3 — Greymark Under Siege: five buildings, 12 villagers to rescue, Necrotic Shard objective, Greymark Rescue tracker, four new actors.
- Previous release: **2.2.17** (tag `2.2.17`, commit `2e5b489`, Publish run 51453431926 succeeded; release assets verified). Story update: the Sentient Spellbook wiped the party's memory of Castle Mournwatch, so they do not remember how they got there. They came under a deal with the Grand Wizard of Shadowfen to steal the spellbook in return for potions of transformation. Updated builders, scene JSONs, actor bio, docs, README, module description and import dialog; no code or feature changes.
- Previous: 2.2.16 (tag `2.2.16`, commit `f33230c`). Adds E4/E8 hazard automation, untested in Foundry (see Task E4/E8).
- Previous: 2.2.15 (tag `2.2.15`, commit `75e25d3`), Publish run 51246691839 succeeded; release assets verified.
- 2.2.14 (tag `2.2.14`, commit `528dbce`), Publish verified.
- T1, T2, T3, T5, T7 shipped in 2.2.15.
- Clone test world: `mournwatch-test` copy on `http://localhost:30002` (headless server, data in `%TEMP%\opencode\foundry-clean`). GM password `clonegm`, Player2 `cloneplayer`. Live world `mournwatch-test` on port 30000 is untouched.
- Full end-to-end run completed on the clone (castle, Library, Vault, five forest scenes, Lantern Glade, Warden's Gate, Forest Trail 5 of 5). Record: `%TEMP%\opencode\foundry-test\TEST-REPORT.md`.
- Other status: `foundry-macros` 1.0.9 (commit `a7f366a`, tag `1.0.9`) fixed GM Apply on player damage cards.
- `docs/gm-run-notes.md` is now tracked (added in 2.2.17).
- Part 3 visual polish shipped in 2.3.1; still not started: per-scene lights and richer props for Parts 1–2.

## Open Tasks
Fixes T1, T2, T3, T5, T7 were released in 2.2.15. Release needs explicit user confirmation.

### Fixes (released in 2.2.15)
- **T1 Spellbook visibility. Done, verified.** `actors/encounters.json` `"playerVisible": true` on Sentient Spellbook; `module-src/scripts/main.js` `ownershipFor(def)` gives LIMITED ownership. Player2 sees the token.
- **T2 First-solve door. Partly done.** Vault and Lantern macros store `doorOpen`, check the puzzle wall on any scene, and retry the relay once; a shut-but-solved puzzle retries on dialog open. Root cause of the original first-solve failure is still unconfirmed (did not reproduce in the full run).
- **T3 Misleading "open" text. Done.** Solved text follows the stored `doorOpen`. Only the open path was exercised; test the shut path.
- **T5 Armour class. Resolved.** Bram and Kaelith: Chain Mail 16 + Shield 2 = AC 18. README in the party source (temp `dnd5e-party-backup-bios`) corrected from 19 to 18.
- **T7 Forest Trail "Go to". Done.** Activates the scene (was `view()`, which moved only the GM). Verified: Player2 followed every scene change.

### Errors from the clone run (23 Dec 2026). Decisions recorded 23 Dec; deferred to a later release.
- Decisions: ship 2.2.15 with E-items deferred; E1 players see default icons; E7 castle read-aloud drawings stay hidden. E4/E8 "stay GM-run" is superseded: automate them (see Task E4/E8).
- **E1 Missing portraits. Fixed in clone 23 Dec.** Portrait PNGs copied from `dnd5e-party\portraits\tokens\` to `Data/images/party/`; all five return 200. Live Data still needs the same copy for real players.
- **E2 Kaelith item identifier. Fixed 23 Dec.** Cause: species identifier `dragonborn-(gold)` in `dnd5e-party` kaelith-voss.json, party-bundle.json, and `make_party.py`. Now `dragonborn-gold`; re-imported clone has no invalid identifiers.
- **E3 Clone compendium DBs. Fixed 23 Dec.** The clone `systems` junction was replaced by a real copy of dnd5e (LOCK file excluded). Compendium DBs open cleanly.
- **E4 Traps not automated.** Vault exit door (1000,1500), Entrance north door (1700,2000), Library spellbook pedestal (460,750), and forest hazards (snare, river, broken span, webbing) are text notes only. Nothing triggers when the party opens or crosses them. Decided 23 Dec: automate. See Task E4/E8.
- **E5 Perception not rolled.** Secret door (DC 15), trap detection (DC 15), and forest snare (DC 15) were stood in for by GM action. Decide how the party rolls.
- **E6 Combat not run. Open.** Placed encounter tokens (wolves, Mossback, spiders, Hollow Warden) were never fought. 23 Dec: the clone world has only the Escape macros active; install `foundry-macros` into the clone first.
- **E7 Castle read-aloud hidden.** The Magic Room and Entrance Hall read-aloud drawings are `hidden: true`, so Player2 cannot see them. Forest read-aloud does reach players through the Forest Trail. Confirm the intended design and fix the drawing visibility if needed.
- **E8 Hazards not enforced by movement.** Forest river, broken span, and bridge gap are drawings only; path checks pass through them. Same as E4 for the forest. Open. See Task E4/E8.
- **E9 Spellbook route stall.** A GM move from (3451,300) stalled because the Magic Room west wall is solid except the door at y 200-300. Route waypoints must go through the door span. Not a module bug; note for any scripted route.
- **E10 PCs stack on one square. Fixed in test walks 23 Dec.** Each PC is assigned its own reachable cell. Module exit positions are unchanged.
- **E11 Token refusals (earlier).** GM updates to Bram and Kaelith were silently refused until the tokens were recreated; off-grid positions appeared during player `token.move`. Not reproduced in the full run. Recheck on a fresh clone and capture the server log if it recurs.
- **E12 Puzzle first-solve door (earlier).** Same as T2; not reproduced in the full run.

### Task: fix E4 and E8 (automate traps and hazards)
Requested 23 Dec 2026. Implemented in 2.2.16 (source and build only). Not tested in Foundry: clone server (port 30002) was not running. Acceptance below is still open.
- Built: castle trapped doors (`trapped` flag) fire from the active GM client in `updateWall` when `ds` becomes open. Card for the opener's character: Constitution save DC 15, 2d6 poison on failure (applied by the owner). Library pedestal: GM runs `game.castleMournwatch.pedestalTrap(actorOrName)`.
- Built: Broken Bridge crossing lines at y=800 (`move: 0`, flag `hazard`): stepping stones (DC 12 Acrobatics, one check not four), broken span (DC 15 Athletics), fallen log (DC 14 Acrobatics). `preUpdateToken` cancels a PC move that crosses one and posts a card; a pass moves the token to the stored destination with `HAZARD_BYPASS`. A fail keeps the PC blocked; fall damage is GM-applied.
- Card status lives in chat message flags. Each PC resolves each hazard once until `game.castleMournwatch.resetHazards()`. Castle cards are posted by the GM, so the roll button disables locally only.
- Known gaps: forest fall damage not automated; the river has no separate line (bank walls already force the three crossings); the Library pedestal is GM-triggered; E5 and E6 still open.
- Builder side effect: the new walls shift the uid counter, so drawing IDs in `scenes/forest-broken-bridge.json` changed. Content is the same and IDs are unique. Existing worlds need a Replace import to pick it up.
- **Castle traps:** Vault exit door (1000,1500) and Entrance north door (1700,2000) are 2d6 poison, DC 15 Perception or Thieves' Tools. Library spellbook pedestal (460,750) is inside the Library. Built by `poison_trap()` in `tools/build_castle_scene.py`.
- **Forest hazards:** snare (Hunter's Gate, DC 15 Perception, 1d6 piercing and grappled), river current and fallen log / stepping stones (Broken Bridge), broken span (12 ft, DC 15 Athletics leap), webbing bands (Tangled Hollow, DC 15 / DC 16 checks). Built in `tools/build_forest_scenes.py`.
- **Approach to decide before coding:**
  - Trigger: when a door's `ds` changes to open, or a token crosses the hazard line (GM-side hook on `updateWall` / `updateToken`, which players cannot do directly, so route through a GM client via `game.socket` like the puzzle relay).
  - Outcome: a chat card with the DC and a save/check button for the affected PC; damage or condition applied by the owning player or via the GM Apply pattern in `foundry-macros`.
  - Movement: broken span and river need an enforced crossing (movement-blocking walls with a jump check, or a check on crossing). Keep the intended route passable.
  - Re-trigger rule: each trap fires once per PC per visit, unless reset by the GM.
- **Constraints:** edit the builders, never `scenes/*.json`. Preserve trap coordinates, wall and door flags, puzzle and forestTrail data, and unique IDs. Run `tools/build-module.mjs` after changes and re-run the ID uniqueness check.
- **Acceptance (clone test):** a player opens the Vault exit door, the Entrance north door, and crosses the forest river; each triggers exactly one card with the right DC and result; the broken span blocks without a check; the Forest Trail still completes.

### Housekeeping
- **H1 Done.** Released as 2.2.15 (commit `75e25d3`, tag `2.2.15`).
- **H2 Done.** Mock tests re-run; all pass. `test_fixes.cjs` failed because the harness did not simulate `game.scenes` iteration or register the canvas scene. Harness fixed, module code unchanged.
- **H3 Open.** Party source still outside the repo in temp `dnd5e-party-backup-bios`. Portrait PNGs are not on disk.
- **H4 Done.** 2.2.14 and 2.2.15 Publish runs succeeded; release assets verified.
- **H5 Open.** On 23 Dec, headless Chrome (port 9222) and the clone server (port 30002) were still running, along with live world port 30000. Clone and GM Chrome (9223) stopped after the 23 Dec run. Stop the clone and Chrome processes when testing is finished. Do not stop port 30000 without asking.

## Decisions & Constraints
- Scene JSONs are generated. Edit `tools/build_castle_scene.py`, `tools/build_forest_scenes.py` or `tools/build_greymark_scene.py`, never `scenes/*.json`. Build order: `python tools/build_castle_scene.py`, `python tools/build_forest_scenes.py`, `python tools/build_greymark_scene.py`, `node tools/build-module.mjs` (set `MODULE_REPO=toffeesp/Escape-from-Castle-Mournwatch`).
- Preserve walls, door coordinates and flags, puzzle and forestTrail data, notes, names, macro contracts, deterministic seeded output, and unique IDs. Update coordinates consistently across flags and macros.
- Flag scope: `escape-from-castle-mournwatch` for map flags; `world` for macro state. Scene and macro names must match the generated names exactly (em dash). Import folder: "Castle Mournwatch".
- Lantern hash and order stay in sync: `LANTERN_ORDER` and `LANTERN_HASH` in the forest builder, `CFG.answerHash` in `macros/lantern-glade.js`, and scene `puzzle.solutionHash` (recompute with `game.__lanternGladeBuild([...])`).
- Console API: `game.castleMournwatch` (`import`, `open`, `setPuzzleDoor`).
- `dist/` is gitignored. The publish workflow requires the tag to equal the module version. Release steps: bump `module-src/module.json`, commit, push `main` and the tag, only after explicit user confirmation.
- Existing worlds need a Replace import to pick up ownership, spell slot, actor item, or macro changes.

## Key Files
- `tools/build_castle_scene.py`: Part 1 builder (`CENTRE_OFFSET`, `ROOM_MAP`, `poison_trap()`).
- `tools/build_forest_scenes.py`: Part 2 builder (`SceneBuilder`, `build_*`, `BUILDERS`); also reuses its geometry helpers for Part 3.
- `tools/build_greymark_scene.py`: Part 3 builder (`VillageBuilder`, 5 buildings, 12 villagers, `greymark` flags).
- `tools/build-module.mjs`: copies scene and macro files, validates JSON.
- `macros/vault-seals.js`, `macros/lantern-glade.js` (puzzles), `macros/forest-trail.js` (Part 2 tracker), `macros/greymark-rescue.js` (Part 3 rescue tracker).
- `module-src/scripts/main.js`: registries, import dialog, console API, GM door relay (`updatePuzzleDoor`, `DOOR_TIMEOUT_MS` 6000).
- `module-src/module.json`: `"socket": true`, compatibility minimum and verified `14`, version `2.3.1`.
- `actors/encounters.json`: 16 NPCs and creatures with items (4 added for Part 3). `docs/encounters.md`: budgets and stat blocks.
- `.github/workflows/publish.yml`: runs all three Python builders, then the module builder.

## Pitfalls
- Foundry v14 deep-merges flag updates. Replace the whole value: `{ flags: { world: { forestTrail: foundry.data.operators.ForcedReplacement.create(st) } } }`. `foundry.utils._replace` and `_del` are undefined.
- Players cannot update Wall documents, even on scenes they own. Puzzle door opens go through a GM client via `game.socket`. Players can open ordinary doors (door state update accepted).
- Success toasts and cards must depend on the actual relay result and the verified wall state.
- Drawing helpers return documents only. Call sites must use `self.add(...)` or `b.add(...)`. Re-run the ID uniqueness check after editing scene code.
- Token `move` returns before the animation ends. Wait until position is stable. Waypoints must pass through door spans. GM updates to a token mid-move can be overwritten.
- PowerShell can mangle non-ASCII. Use `\u2014` escapes in JS, and write files as UTF-8.
- Known v14 deprecation warnings (V1 Dialog, fog.exploration, Scene#templates, applyRollMode) are expected and not Escape defects.
- Scene grid: castle 100 px, forest 100 px. Token size 1 = 100 px.
