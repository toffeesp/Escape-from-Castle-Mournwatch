# Escape from Castle Mournwatch

A two-part adventure for Foundry VTT (v14+), packaged as a module.

## Contents

### Part 1 — Castle Mournwatch

- **Castle Mournwatch** scene: Library, Vault, Great Hall, Guard Hall, Armory,
  Entrance Hall and a hidden Crypt, linked by corridors and a secret passage.
  Walls, doors, lights, furniture and GM room notes are included.
  - Start: the party wakes in the Magic Room, their memory of the castle
    wiped by the Sentient Spellbook, so they do not remember how they got
    there. They came because of a bargain with the Grand Wizard of Shadowfen:
    steal the spellbook from Castle Mournwatch in return for potions of
    transformation. They must get it out of the castle safely. It starts
    awake and helps or hinders as it sees fit.
  - Goal: get the spellbook out through the Entrance Hall's south doors. Route:
    Magic Room → Antichamber → Crypt passage → Crypt → secret corridor → Guard
    Hall or Library → Great Hall → Entrance Hall.
  - Library: central pedestal holding a spellbook.
  - Trapped doors: poison needle (DC 15 Perception to spot, DC 15 Thieves' Tools
    to disable, 2d6 poison, DC 15 Constitution save) on the Vault exit and the
    Entrance Hall north door.
  - Secret doors between the Library and Guard Hall (DC 15 Perception).
  - Vault: locked inner door opened by the Seals of the Three Lights puzzle.
- **Vault Seals** macro: the rune-sequence puzzle that unlocks the inner vault
  door. A player's solve asks a connected GM client to open the door; if no GM
  answers, the solved state is kept and the card asks the GM to open it.

### Part 2 — Mournwatch Wood

After escaping Castle Mournwatch through the Entrance Hall's south door with the
spellbook they were sent to steal for the Grand Wizard of Shadowfen in return
for potions of transformation, the party flees north along the old Warden's
Walk through five linked forest scenes (each with its own map, walls, terrain,
lights, GM notes and encounter flags; the spellbook can keep helping or
hindering as the GM sees fit):

1. **Mournwatch Wood — The Hunter's Gate**: forest edge with the ruined Hunter's
   Gate, wrecked cart, wolf pack, hidden snare and the trail north.
2. **Mournwatch Wood — The Broken Bridge**: river gorge with three crossings
   (stepping stones, broken bridge gap to leap, fallen log), carved lantern
   rhyme, and Mossback the bridge-troll's toll.
3. **Mournwatch Wood — The Tangled Hollow**: cliff-walled web-choked ravine with
   webbing hazards, canopy spiders and the cocooned merchant Brina of Greymark.
4. **Mournwatch Wood — The Lantern Glade**: moonlit ring of standing stones with
   three lantern posts, a riddle monolith, keeper's oak and the locked thorn
   gate.
5. **Mournwatch Wood — The Warden's Gate**: hilltop ring of fox/owl/stag stones,
   the Hollow Warden (parley, trial or combat) and the locked Warden's Gate
   leading to the Wayfarer's Road.

Supporting Part 2 macros:

- **Lantern Glade**: the three-lantern sequence puzzle (Fox → Owl → Stag) for
  The Lantern Glade. Opens the thorn gate on success and records the Warden's
  Favor; the GM can reset it. Players need Observer on the macro; the GM runs
  it once first to create the "Lantern Glade — State" journal. A player's solve
  asks a connected GM client to open the gate; the Favor is recorded even if
  no GM answers.
- **Forest Trail**: trail tracker and GM tool. On any forest scene it shows the
  stage, read-aloud text, goal, progress pips and whether the Warden's Favor
  has been earned. GMs can mark/reopen stages, jump to the next or previous
  scene, open the Warden's Gate on the final scene, and clear progress. The GM
  runs it once first to create the "Forest Trail — State" journal.

## Install

In Foundry: Game Setup -> Add-on Modules -> Install Module -> Manifest URL:

    https://github.com/toffeesp/Escape-from-Castle-Mournwatch/releases/latest/download/module.json

Enable the module in a world and log in as GM. The import dialog creates the
scenes and macros in a "Castle Mournwatch" folder. Existing copies are kept
unless you tick "Replace existing copies". Re-open the dialog at any time with:

    game.castleMournwatch.open()

Imported scenes default to **Observer** ownership for players, so an activated
scene is visible to the whole party instead of a black canvas. Lower a scene's
default ownership in its configuration if you want to hide it until play.
Scenes already imported keep their existing permissions unless you import them
with "Replace existing copies" (which recreates them) or adjust the scene.
Encounter actors imported before 2.2.13 should also be imported with "Replace"
to pick up working NPC spell slots.

Console API (GM):

    game.castleMournwatch.import({ scene: true, macro: true, replace: false })
    game.castleMournwatch.import({ scene: ["lantern-glade"], macro: ["lantern-glade"], replace: true })

`scene` and `macro` accept `true` (all items) or an array of content keys,
names or file paths.

Players need the **Use Script Macros** permission to run Vault Seals, Lantern
Glade and Forest Trail. The GM runs each macro once first to create its state
journal; the Lantern Glade and Forest Trail journals are created with Owner
permission for players by default.

Vault Seals and Lantern Glade open their door or gate through a connected GM
client (the module relays the update over its socket, because Foundry does not
let players update walls). If no GM client is connected when a player solves a
puzzle, the solve, attempt and Warden's Favor are still saved; the GM opens the
door or gate manually, and a GM Reset relocks it as usual.

## Build

    python tools/build_castle_scene.py
    python tools/build_forest_scenes.py
    node tools/build-module.mjs

`build_castle_scene.py` writes `scenes/castle-mournwatch.json`.
`build_forest_scenes.py` writes the five `scenes/forest-*.json` Part 2 scenes.
`build-module.mjs` writes the module folder and release assets to `dist/`.

## Publish

The `Publish` GitHub Action builds and attaches `module.json` and
`escape-from-castle-mournwatch.zip` to a release.

1. Increase `version` in `module-src/module.json`.
2. Commit and push.
3. Tag the commit with the same version and push the tag:

       git tag 1.0.1
       git push origin 1.0.1

Or run the workflow from the Actions tab; it publishes the current version.
