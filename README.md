# Escape from Castle Mournwatch

A four-part adventure for Foundry VTT (v14+), packaged as a module.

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

### Part 3 — Greymark Under Siege

After the Warden's Gate, the Wayfarer's Road leads into **Greymark**, a small
way-village on the road to Shadowfen. A shattered black corpse-cart bearing a
Shadowfen rune lies in the square, its Necrotic Shard raising the dead. The
party arrives as the village is overrun.

- **Greymark — Under Siege** scene: one village square with five enterable
  buildings, doors, lights, terrain, GM notes and encounter flags.
  1. **Dawn Chapel** (NW) — Sister Maren + 2 villagers; safe rally point and
     consecration font.
  2. **The Wayfarer Inn** (W) — Innkeeper Dalla, a traveler and a child upstairs;
     oil lamp fire hazard and barricadable stair door.
  3. **Miller's Millhouse** (NE) — Miller Tomas, Lysa and Joren; mill wheel lever
     trap.
  4. **Branik's Forge** (SW) — Branik and apprentice Pell; hot forge hazard.
  5. **Mayor's Hall** (SE) - Mayor Hesta and 1 villager in the cellar; the
     Corpse-Cart Husk prowls outside.
- **Goal:** save as many of the **12 villagers** as possible and **stop the
  zombies** by destroying the Necrotic Shard (AC 13, 15 HP, radiant-vulnerable)
  or consecrating it at the Dawn Chapel font (DC 13 Religion, or free if Sister
  Maren is available). Neutralizing the shard collapses every zombie in the
  village at the end of the round.
- **Greymark Rescue** macro: shows the five buildings, villagers saved/lost,
  round pressure and shard status. GMs can mark buildings Saved / Threatened /
  Overrun, toggle Sister Maren, advance the round, set the shard's status and
  reset progress. The GM runs it once first to create the "Greymark Rescue —
  State" journal (created with Owner permission for players).

### Part 4 — Shadowfen: The Grand Wizard's Sanctum (boss battle)

The north road from Greymark leads at last to Shadowfen, where the party faces
their patron, the **Grand Wizard of Shadowfen**, in the main hall of his
sanctum. The bargain is broken: the potions of transformation were never meant
for them, and the Grand Wizard means to take the Sentient Spellbook and add
the party to his dead.

- **Shadowfen — The Grand Wizard's Sanctum** scene: one big battle map of the
  Grand Wizard's main room — a south double-door entrance with a carpet runner
  to the north dais, six obsidian pillars and two guardian statues for cover,
  the glowing **ritual circle** at the centre, four **rune circles** for the
  Acolytes at (1000,850), (1500,850), (1000,1350) and (1500,1350), four
  **crypt niches** on the side walls, the tiered dais and **Shadow Throne**,
  the Eye of Shadowfen stained-glass window, a west study of Shadowfen tomes,
  an east alchemy lab holding the **potions of transformation**, a tribute
  chest, an embalming slab, the shadow mirror and ambient green braziers and
  lights.
- **The Grand Wizard of Shadowfen** (CR 5, 1,800 XP) — the boss. AC 15 (17
  while his Soul Ward holds), 99 HP, Umbral Bolt and Staff of Shadowfen,
  spellcasting up to 3rd level, Shadow Step, Legendary Resistance (2/day),
  two legendary actions per round and an **Umbral Form** phase when reduced to
  49 HP or fewer. At 0 HP he dies and the ritual collapses.
- **Shadowfen Acolytes** (CR 1/2, 100 XP each) — four chanters on the rune
  circles. While at least two chant, the Grand Wizard has **Soul Ward** (+2
  AC, damage taken reduced by 5) and the ritual raises one **Zombie** in a
  free crypt niche at the end of each round (maximum 4 raised).
- **Zombies** — the existing Zombie actor (CR 1/4). Four start in the hall;
  more rise from the crypt niches while the chorus holds.
- **Goal:** break the Acolytes' chorus to drop Soul Ward, then destroy the
  Grand Wizard. He enters Umbral Form at 49 HP or fewer (resistant to
  nonmagical bludgeoning, piercing and slashing, stronger Umbral Bolts).
  Scaling for 3, 4 and 5 PCs is in `docs/gm-run-notes.md` and
  `docs/encounters.md`.
- **Shadowfen Boss Battle** macro: Part 4 tracker. Shows the round, Acolytes
  chanting/silent, Soul Ward state, the Grand Wizard's phase and the Zombies
  risen. The GM can set each Acolyte Chanting or Silent, set the boss phase,
  **End round** (auto-raises one Zombie while 2+ Acolytes chant and the boss
  lives, up to 4; ±1 buttons adjust by hand) and reset progress. The GM runs
  it once first to create the "Shadowfen Boss Battle — State" journal
  (created with Owner permission for players).

### Encounter actors and token art

Encounter NPCs and creatures for all four parts are imported as actors. Each
has a simple, identifiable token image bundled with the module under
`assets/tokens/` — for example the watch sergeant's gold-chevron shield,
Mossback's tusked troll face, the Hollow Warden's bramble-crowned tree, the
Shadowfen Acolyte's masked hood and the Grand Wizard's emerald circlet and
shadow staff. The Sentient Spellbook keeps its book icon. Existing actors
imported before a token was added need the actors import with **Replace
existing copies** ticked to pick up the new portraits and prototype token
art; unlinked tokens already placed on a scene keep their old art until they
are replaced.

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
to pick up working NPC spell slots; actors imported before the token art was
added also need "Replace" ticked to pick up their new token images.

Console API (GM):

    game.castleMournwatch.import({ scene: true, macro: true, replace: false })
    game.castleMournwatch.import({ scene: ["lantern-glade"], macro: ["lantern-glade"], replace: true })

`scene` and `macro` accept `true` (all items) or an array of content keys,
names or file paths.

Players need the **Use Script Macros** permission to run Vault Seals, Lantern
Glade, Forest Trail, Greymark Rescue and Shadowfen Boss Battle. The GM runs
each macro once first to create its state journal; the Lantern Glade, Forest
Trail, Greymark Rescue and Shadowfen Boss Battle journals are created with
Owner permission for players by default.

Vault Seals and Lantern Glade open their door or gate through a connected GM
client (the module relays the update over its socket, because Foundry does not
let players update walls). If no GM client is connected when a player solves a
puzzle, the solve, attempt and Warden's Favor are still saved; the GM opens the
door or gate manually, and a GM Reset relocks it as usual.

## Build

    python tools/build_castle_scene.py
    python tools/build_forest_scenes.py
    python tools/build_greymark_scene.py
    python tools/build_shadowfen_scene.py
    node tools/build-module.mjs

`build_castle_scene.py` writes `scenes/castle-mournwatch.json`.
`build_forest_scenes.py` writes the five `scenes/forest-*.json` Part 2 scenes.
`build_greymark_scene.py` writes `scenes/greymark-under-siege.json`.
`build_shadowfen_scene.py` writes `scenes/shadowfen-sanctum.json`.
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
