# GM Run Notes: Escape from Castle Mournwatch

Version 2.4.0. Rules: D&D 2024 (5.5e), dnd5e system, Foundry VTT v14+. Party: 3–5 characters at level 3.

This guide covers setup, running each scene in order, puzzle answers, encounters, traps and hazards, and resets. Stat blocks are in `docs/encounters.md`. The GM room notes inside each scene carry the same detail at the table.

---

## 1. Before the Session

### Install and import
1. Install the module from the manifest URL in `README.md`, enable it in the world, and log in as GM.
2. The import dialog opens once per version. Tick **Scenes**, **Macros** and **Actors** and press Import. Everything lands in the "Castle Mournwatch" folder.
3. Re-open the dialog any time with `game.castleMournwatch.open()`.
4. If you imported an earlier version, tick **Replace existing copies**. Old scenes, macros and actors will not pick up new ownership, spell slot or hazard changes without it.

### Scenes and permissions
- Scenes import with **Observer** ownership for players. Hide a scene in its configuration until you want the party there.
- Activate **Castle Mournwatch** to start. Activate each Mournwatch Wood scene as the party reaches it, or use the Forest Trail "Go to" button (it moves everyone). Activate **Greymark — Under Siege** when the party leaves the Warden's Gate for the Wayfarer's Road.

### Macros and journals
- Players need the **Use Script Macros** permission to run Vault Seals, Lantern Glade, Forest Trail, Greymark Rescue and Shadowfen Boss Battle.
- Run each macro once as GM first. This creates its state journal: "Vault Seals — State", "Lantern Glade — State", "Forest Trail — State", "Greymark Rescue — State" and "Shadowfen Boss Battle — State". The journals are created with Owner permission for players.
- A connected GM client must be online for a puzzle solve to open a door or gate. If none is connected, the solve is still saved and you open it by hand.

### Party prep
- Make sure each PC has a **user-assigned character** if you want traps and hazards to target the right actor. Trap cards use the character assigned to the user who opens the door or makes the move.
- Give each PC a token on the Magic Room start point. Place the party before the first round.
- Pre-roll or have ready: Constitution saves (castle traps), Perception (DC 15 for secret door and trap spotting), and Athletics / Acrobatics for the forest crossings.
- Check the Sentient Spellbook actor is imported with its spell slots (4 first-level, 2 second-level).

### Materials to have open
- `docs/encounters.md` (stat blocks and budgets).
- The Forest Trail macro (for the forest scenes), the Lantern Glade macro, the Greymark Rescue macro (for Part 3) and the Shadowfen Boss Battle macro (for Part 4).
- This file.

---

## 2. Quick Reference

| Thing | Answer or value |
|---|---|
| Vault Seals order | **Sun → Moon → Star** (Dawn, Dusk, Guide) |
| Lantern Glade order | **Fox → Owl → Stag** (Quick-foot, Round-eye, Crown-antler) |
| Lantern rhyme | "Quick-foot leads. Round-eye follows. Crown-antler closes." |
| Mossback's riddle | "What has a crown but no head, watches with round eyes but never sleeps, and runs without feet?" → the three lanterns |
| Mossback's toll | 10 gp in coin or valuables, a hot meal or 2 days' rations, or DC 18 Persuasion / DC 17 Deception |
| Poison needle trap | DC 15 Perception to spot, DC 15 Thieves' Tools to disable, DC 15 Constitution save, 2d6 poison on failure |
| Sentient Spellbook | Never destroyed unless the party attacks it. Destroying it fails the mission. It wiped the party's memory of the castle. |
| Warden's Favor | Earned by solving the Lantern Glade puzzle. Forcing the thorn gate earns no favor. |
| Shadowfen Soul Ward | While 2+ Shadowfen Acolytes chant on the rune circles: Grand Wizard AC 17 and damage he takes reduced by 5 |
| Grand Wizard phases | Phase 1 above 49 HP; Umbral Form at 49 HP or fewer (nonmagical B/P/S resistance, Umbral Bolt 3d6+3); dead at 0 HP |
| Warden's Gate to Shadowfen | Greymark's north road continues to Shadowfen; the sanctum boss battle is the Part 4 finale |

---

## 3. Story Summary

The party wakes in the **Magic Room** of Castle Mournwatch with their memories of the castle wiped by the **Sentient Spellbook**, so they do not remember how they got there, who owns the castle, or how to leave. Their names and skills remain, and so does the reason they came: they made a deal with the **Grand Wizard of Shadowfen** to steal the spellbook in return for **potions of transformation**. The **Sentient Spellbook** hovering over the lectern is the book they came to steal, and it must be carried out safely to claim the potions.

They leave through the castle, into the old **Mournwatch Wood**, and north along the Warden's Walk through five forest scenes. Each forest scene has a puzzle, a fight, or a choice. The Warden's Gate leads to the Wayfarer's Road and the village of Greymark, which ends Part 2.

In **Part 3**, the party reaches Greymark on the way to Shadowfen to find the village invaded by zombies loosed from a Shadowfen corpse-cart. They must save as many of its 12 villagers as possible and stop the dead by destroying or consecrating the Necrotic Shard.

In **Part 4**, the north road reaches Shadowfen and the party enters the Grand Wizard's sanctum to claim their bargain. The Grand Wizard means to take the Sentient Spellbook and turn the party into his dead. The finale is a boss battle against the Grand Wizard of Shadowfen, his chanting Acolytes and the Zombies rising from his crypt niches.

The spellbook is awake from the start and is the source of the party's memory loss. It **helps or hinders as it sees fit** and can keep doing so through the whole adventure. Plan its behaviour in advance: each scene lists sample help and hinder actions in `docs/encounters.md`.

---

## 4. Part 1: Castle Mournwatch

### Route and layout
Start: **Magic Room** (east). Escape: **Entrance Hall south doors** (into the Wood).

Route: Magic Room → Antichamber → crypt passage → **Crypt** → secret corridor → **Guard Hall** or **Library** → **Great Hall** → **Entrance Hall** → south doors.

Other rooms: **Vault** (optional, puzzle), **Armory** (optional, Animated Armor). The Library and Vault are adjacent; the Guard Hall and Armory are adjacent.

### Room by room

**Magic Room (party start).** The ring of violet sigils, the hovering spellbook, and the lectern. The party wakes here with their memory of the castle wiped by the spellbook; they recall only their bargain with the Grand Wizard of Shadowfen to steal it in return for potions of transformation. The only exit is west to the Antichamber. Play the spellbook as described in section 7. It can leave the room with them: it floats if willing, or is carried if not. It helps or hinders through the castle.

**Antichamber.** Four wizard statues, one per corner, each holding a staff. Touching a staff animates a **Statue Sentinel** (optional, CR 2, 450 XP). Only one moves at a time. Walking past without touching a staff is safe. The spellbook may help or make things worse.

**Crypt passage and Crypt.** The party passes the crypt east door into the Crypt. Three coffins hold former lords. The central lid is loose and hides a **stamped signet ring**. The funerary relief on the north wall points to that coffin. Lifting the signet ring wakes the **Crypt Revenant** (CR 3, 700 XP). It fights until destroyed, or retreats into its coffin if the ring is put back. Passing without touching the coffins is safe.

**Secret corridor (Library ↔ Guard Hall).** Two secret doors: west at the Library and east at Guard Hall. Each needs **DC 15 Perception** to find from either room. Open them as the GM once found.

**Guard Hall.** Off-duty **Watch Sergeant and 2 Guards** (see `docs/encounters.md`). They wake and fight if the Vault alarm sounds, the Armory suit activates, or the party fails a group Stealth check against their passive Perception (12). A spellbook that hinders the party may wake them too. The iron-banded chest holds **20 gp and a duty roster**. The hidden west door opens to the secret passage (DC 15 Perception). The duty roster lists the watches.

**Library.** Central pedestal with an open spellbook. Lifting it from the pedestal triggers a **poison needle** (DC 15 Perception to spot, DC 15 Thieves' Tools to disable, DC 15 Constitution save, 2d6 poison). The book is an ordinary book of three first-level spells, not the Sentient Spellbook. In 2.2.16 this trap is GM-triggered: run `game.castleMournwatch.pedestalTrap("Character Name")` (or pass the actor) when the party lifts the book. The trap card appears in chat. The affected PC clicks Roll to make the save.

**Vault.** Optional. The locked inner door opens with the Seals of Three Lights puzzle (see section 5). The **exit door to the Great Hall** is trapped (poison needle). The chests hold gold and the coin relief and ledger are flavour. The Vault alarm sounds on a wrong order and wakes the Guard Hall.

**Armory.** Optional. Lifting the **masterwork blade** from the workbench animates an **Animated Armor** (CR 1, 200 XP) that fights until destroyed. The tool board lists the blade. The forge is cold.

**Great Hall.** The hub. West doors to the Library and Vault corridors, east doors to Guard Hall and Armory, south to the Entrance Hall. The lord's throne and the orders plaque name the two watches. The party carries the spellbook through here.

**Entrance Hall.** The **north door** from the Great Hall is trapped with a poison needle (same stats as the other traps). The **south doors** open onto the Mournwatch Wood and end Part 1. Stone guardians flank the sealed inner door; they are decoration, not creatures.

### Castle traps (automated in 2.2.16)
| Trap | Where | Trigger | Automated? |
|---|---|---|---|
| Poison needle | Vault exit door (Great Hall side) | Opening the door | Yes. A card appears for the character who opened it. |
| Poison needle | Entrance Hall north door | Opening the door | Yes. Same as above. |
| Poison needle | Library spellbook pedestal | Lifting the book | GM-triggered with `game.castleMournwatch.pedestalTrap(...)`. |

How the card works: the card lists the save (Constitution DC 15). The owning player clicks **Roll Constitution save DC 15**. On a failure, the module rolls 2d6 and reduces the character's HP. The button locks after one roll.

Each trap fires once per character per visit. To reset all traps and hazards, see section 9.

### Perception and detection
Secret doors and trap spotting use **Perception DC 15**. Roll it as a player check in the moment. The module does not roll perception for the party.

---

## 5. Puzzle: Seals of the Three Lights (Vault)

- **Location:** the Vault's locked inner door. Its puzzle flag is `seals-of-three-lights`.
- **Clue:** the plaque on the wall reads "Seals of Three Lights — Dawn (Sun) - Dusk (Moon) - Guide (Star)".
- **Solution:** set the three rune seals in order **Sun, Moon, Star**.
- **Macro:** Vault Seals. Players click the runes in order and press "Test the seals".
- **Success:** the inner door opens. A player's solve asks a connected GM client to open the door.
- **Wrong order:** an alarm sounds, the seals reset, and the attempt is whispered to the GM. The alarm wakes the Guard Hall.
- **If no GM is connected:** the solve is saved and the door stays shut. Open it manually.

GM Reset in the Vault Seals macro relocks the door and clears the sequence.

---

## 6. Part 2: Mournwatch Wood

After the south doors, the party enters the Wood. Five scenes run in this order: The Hunter's Gate → The Broken Bridge → The Tangled Hollow → The Lantern Glade → The Warden's Gate.

The **Forest Trail** macro tracks progress and shows each scene's read-aloud text and goal. Its "Go to" button activates the scene for everyone. Mark stages as done when the party clears them.

### Scene 1: The Hunter's Gate
- **Read-aloud:** the ruined gateway, the hunter's path north under oaks, something moving in the thicket east of the wrecked cart.
- **Encounter:** **2 Wolves** in the eastern thicket (add a third for 5 PCs). They strike when the party passes the cart, or at nightfall if the party camps. Stealth for initiative. DC 16 Perception spots them in the brush. DC 14 Survival reads the tracks and stops them flanking. A held torch or fire forces DC 15 Wisdom saves. A successful DC 15 Intimidation drives them off for 1 minute.
- **Loot if driven off:** a torn satchel by the den holds 2 potions of healing, 12 sp, and a silver locket worth 2 gp.
- **Hazard:** a **snare** beside the cart path, DC 15 Perception to spot. A creature that steps on it takes 1d6 piercing and is grabbed (Escape DC 14, or Thieves' Tools DC 13 to disable). The snare is GM-applied: apply the damage and grapple yourself.
- **Cart:** two days' rations, a 50-ft rope, and a strongbox (Thieves' Tools DC 15, 12 gp).
- **Signpost:** "Warden's Walk — North" and "Greymark — 9 miles".
- **Exit:** north trail to The Broken Bridge.

### Scene 2: The Broken Bridge
- **Read-aloud:** a chill river gorge, a broken stone bridge, three ways across.
- **Crossings (automated in 2.2.16):** three hazard lines cross the river. Each one stops a PC's move and posts a card. The PC clicks **Roll** and, on a pass, moves across.

| Crossing | Position | Check | Pass | Fail |
|---|---|---|---|---|
| Stepping stones | West | DC 12 Acrobatics | Cross | 1d6 bludgeoning, prone in the river, DC 14 Athletics to climb out. The move stays blocked. |
| Broken span | Centre | DC 15 Athletics | Clear the 12-ft gap | Fall 20 ft: 2d6 bludgeoning, prone, swept 20 ft. The move stays blocked. |
| Fallen log | East | DC 14 Acrobatics | Cross the log | 1d6 bludgeoning, prone. The move stays blocked. |

- **Falls are GM-applied.** The card states the damage. Apply it yourself and move the PC as you see fit.
- **The river:** 15 ft wide, fast current. A creature in the water is swept 20 ft downstream at the start of its turn unless it succeeds at DC 15 Athletics to reach a bank. An ally can pull it out with DC 14 Athletics. Use this at the table if a PC ends up in the water.
- **Mossback the Bridge-Troll** (Ogre, CR 2, 450 XP) lairs beneath the south span. He emerges when anyone sets foot on the bridge or enters the east bank. His toll is 10 gp in coin or valuables, a hot meal or 2 days' rations, or a DC 18 Persuasion or DC 17 Deception. Paying or satisfying him grants safe passage to the whole party. He asks his riddle first: "What has a crown but no head, watches with round eyes but never sleeps, and runs without feet?" The answer is the three lanterns. If attacked or cheated, he fights from the bridge and the river. At half HP or on fire, he dives into the river and flees, cursing.
- **Clue:** carved on the south bridgehead and the bridge post: "Quick-foot leads, round-eye follows, crown-antler closes." That is the Lantern Glade order: Fox → Owl → Stag.
- **Cache under the south span** (DC 16 Perception from the bank): 18 gp, 2 potions of healing, a silvered shortsword (25 gp).
- **Exit:** north path to The Tangled Hollow; south back to The Hunter's Gate.

### Scene 3: The Tangled Hollow
- **Read-aloud:** a humid ravine between cliffs, grey webs between dead trees, a moving cocoon.
- **Layout:** the trail enters south and exits north-east. Web bands cross the path near y≈1000 and y≈680.
- **Webbing hazard:** DC 17 Perception to notice tripwebs. Squeezing through a curtain takes DC 15 Acrobatics or DC 16 Athletics to rip a hole. Failure restrains the creature (Escape DC 15, or DC 16 Athletics). Fire destroys a 5-ft section in one round. Optional cliff ledge: DC 14 Acrobatics; failure slides 15 ft and deals 2d6 bludgeoning.
- **Encounter:** **2 Giant Spiders** (CR 1, 200 XP each; add a third for 5 PCs). They hide in the canopy (DC 18 Perception to spot). They drop onto isolated or restrained PCs and retreat if one dies or the central web cluster burns.
- **Brina of Greymark:** a merchant in a living cocoon at the centre. Cutting her free takes 1 minute, or DC 13 Athletics / Thieves' Tools. She gives a **carved fox token** (advantage on one check in the Lantern Glade) and repeats the rhyme. She warns that the Warden's Gate opens only for those who carry the lantern sigil or pass its trial.
- **Loot:** a dead scout's cocoon and satchel: 22 gp, a potion of healing, and a masterwork shortsword (25 gp). Empty cocoons hold only bones.
- **Exit:** north-east switchback to The Lantern Glade; south trail to The Broken Bridge.

### Scene 4: The Lantern Glade (puzzle)
- **Read-aloud:** a silver-lit round glade, eight standing stones, three unlit lanterns (fox, owl, stag), a thorned wall at the north edge, and a moss-covered riddle monolith at the south entrance.
- **Riddle:** "Quick-foot leads. Round-eye follows. Crown-antler closes."
- **Solution:** **Fox → Owl → Stag.**
- **Macro:** Lantern Glade. Players click the lanterns in order and confirm.
- **Success:** the lanterns blaze, the thorn gate opens (wall flagged `puzzle = "lantern-glade"`), and the party gains the **Warden's Favor**. The Forest Trail shows the sigil lit.
- **Wrong order:** the lanterns gutter out, the brambles tighten, and the sequence resets. After repeated wrong attempts, the glade may lash out: the nearest creature makes a **DC 16 Dexterity save** or takes 2d6 piercing from thorns (GM option).
- **Keeper Elowen** watches from her great oak (DC 22 Perception or DC 20 Nature to sense her). She does not attack a party that respects the glade. When the riddle is solved, she appears and grants each PC 1d8 HP and advantage on saves against fear for 24 hours. If the party attacks the trees or burns the brambles, she defends the glade. She prefers to frighten and drive off rather than kill. Stat block: `docs/encounters.md` (non-combat, CR 2).
- **Forcing the thorn gate:** brambles have AC 15, 40 HP per 5-ft section, and are vulnerable to fire. DC 20 Athletics tears through a section, or DC 18 Thieves' Tools unpicks the vines (1 minute per try, and it attracts Elowen). Opening the gate by force gives **no** Warden's Favor.
- **Exit:** north gate to The Warden's Gate; south path to The Tangled Hollow.

### Scene 5: The Warden's Gate (finale)
- **Read-aloud:** a hilltop ring of standing stones, an ancient hollow tree, a stone gate carved with a fox, owl and stag. Two emerald lights open in the hollow of the tree.
- **Hollow Warden** (Awakened Tree, CR 2, 450 XP). It challenges the party: "Who walks my Walk?" It does not fight to the death.

**Three ways through:**
1. **The Warden's Favor.** If the party solved the Lantern Glade puzzle, the Warden bows, the bramble crown withers, and the gate opens in peace.
2. **Trial of the Wood** (skill challenge). Three successes before three failures; each PC attempts one check per round. Suggested checks: Athletics DC 15 (wrestle the roots), Acrobatics DC 15 (slip through the branches), Survival or Nature DC 15 (read the paths and calm the grove), Persuasion or Religion DC 16 (invoke the oaths of the Walk). If any PC fails in a round, the roots lash the party for 1d6 bludgeoning, DC 15 Dexterity save. Three successes: the crown recedes and the gate opens.
3. **Combat.** Use the Awakened Tree stat block. Vulnerable to fire. Its roots have reach 15 ft. It yields at 25% HP or after two rounds of burning, when the bramble crown burns away.

**Clever play:** presenting Brina's fox token, Mossback's peace, or the lantern rhyme, or a DC 18 Persuasion / Religion check at the parley, earns one automatic success toward the trial.

**If the favor was reset:** rule generously based on how the players describe lighting the lanterns.

**Gate:** locked wall flagged `wardenGate`. Open it by hand, or with the Forest Trail button once the Warden is appeased or defeated.

**Warden's Boon:** each PC receives a charm of silver-green wood (crush it to regain 1d8 HP, or swap it for a boon you choose). If the Warden was cleansed by the favor, it also says the road to Greymark is clear and that the castle's hunters will not follow past the gate. If the Warden was defeated, the party can gather 50 gp worth of silver-green heartwood.

**End of Part 2:** the north road leads to the Wayfarer's Road and Greymark. The Forest Trail can stay completed for the next chapter.

---

## 6b. Part 3: Greymark — Under Siege

**Read-aloud:** "The road drops into Greymark, a small way-village of timber and thatch. Smoke hangs low. A black wagon lies shattered beside the square, green light pulsing from a cracked crystal among the corpses. Villagers pound on doors and cry from windows as shambling figures drag themselves through the mud. From somewhere ahead, a child screams."

**Goal:** save as many of the **12 villagers** as possible and **stop the zombies**. The south road returns to The Warden's Gate; the north road continues toward Shadowfen once the village is safe.

### Stopping the zombies — the Necrotic Shard
- The **Necrotic Shard** sits in the shattered Shadowfen corpse-cart at **(1550,900)** in the village square. It is an object: AC 13, 15 HP, immune to poison/psychic/necrotic, vulnerable to radiant, resistant to nonmagical weapon damage.
- **Destroy it** by reducing it to 0 HP, or **consecrate it** by carrying it to the Dawn Chapel font at **(550,405)** and using an action with **DC 13 Religion** (automatic if Sister Maren is free and present), or by pouring one of her vials of holy water on it.
- Either way, **every zombie in Greymark collapses inert at the end of the round**, and the Corpse-Cart Husk loses its Shardbound trait and collapses with them.
- **Escalation:** at the end of each round roll d6; on 1–2, one corpse within 60 ft of the shard rises as a Zombie (max +3 added). Use this to create urgency without swamping the party.
- **Spellbook angle:** the corpse-cart bears the Grand Wizard of Shadowfen's rune. The Sentient Spellbook can warn of the undead, cast *sleep* or *web* to hold zombies back, shriek and draw more of them, or sulk about the bargain.

### The five buildings (12 villagers)
| # | Building | Villagers | Zombies | Pressure & features |
|---|---|---:|---:|---|
| 1 | **Dawn Chapel** (NW) | Sister Maren (ally) + 2 | 2 at (650,680), (760,700) | Safe rally point; font at (550,405). Door breaks round 4, Maren endangered round 6. Maren stabilizes one downed villager/PC once, casts *cure wounds* 1/day and carries 2 holy water vials. |
| 2 | **The Wayfarer Inn** (W) | Dalla, 1 traveler, 1 child upstairs | 2 in common room, +1 at stairs round 3 | Stair door barricadable (DC 12 Athletics, buys 2 rounds); oil lamp can be dashed for 1d6 fire in a 5-ft square; east upstairs window escape with a 50-ft rope. Breaks round 3, civilians endangered round 5. |
| 3 | **Miller's Millhouse** (NE) | Tomas, Lysa, Joren (loft) | 2 below | Mill wheel lever at (1800,460): bonus action, creature in wheel space (1640,460) makes DC 13 Strength save or takes 1d10 bludgeoning and falls prone/restrained. Noise draws 1 roaming Zombie on round 2. Millrace: DC 13 Acrobatics or 1d6 bludgeoning. |
| 4 | **Branik's Forge** (SW) | Branik, Pell | 2 outside north door | Hot forge at (390,1550): shove/push a creature into the coals, DC 13 Dex save, 2d6 fire (1d6 on success). Branik can hand a PC a weapon; he fights with a +3 hammer (1d6+1) if freed. |
| 5 | **Mayor's Hall** (SE) | Mayor Hesta + 1 in cellar | 1 Zombie + Corpse-Cart Husk outside | Cellar hatch (DC 10 Perception at 1980,1430) holds until round 6. The Husk and its guard are near the corpse-cart at (1620,890). |

A **roaming Zombie** starts in the square at (1200,1030); the mill wheel or cart crash draws 1 more from the north road (1200,200) on round 2.

### Running the rescue
- **Stage the fight:** keep only 2–4 zombies active at a time. Villagers and barricades buy rounds while the party moves between buildings.
- **Rescue score:** villagers count as saved once escorted to the Dawn Chapel or off the south road. Run **Greymark Rescue** to track each building (Threatened / Saved / Overrun), round pressure, Sister Maren, shard status and the saved count out of 12. 0–3 grim survival, 4–7 hard-won rescue, 8–11 heroic, 12 everyone saved.
- **Downed villagers** are at 0 HP, not instantly dead, unless you want higher stakes. Sister Maren can stabilize one per scene.
- **Rewards:** Mayor Hesta gives 75 gp and a silver moon-charm (1 use: advantage on one death save) if she survives; Sister Maren gives 2 vials of holy water if the chapel stands; the Wayfarer Inn offers free lodging and a rumour that Shadowfen's dead-wagons travel the north road by night; the Husk's wreck holds 20 gp in blackened Shadowfen coins and a lead-lined rune plate.
- **For 3 PCs:** use 7 Zombies instead of 10 and set the Corpse-Cart Husk to 45 HP. Full stat blocks and budgets are in `docs/encounters.md`.

---

## 6c. Part 4: Shadowfen — The Grand Wizard's Sanctum (boss battle)

**Read-aloud:** "The black doors of the sanctum swing open on a hall of obsidian and emerald fire. Six pillars march toward a tiered dais where the Grand Wizard of Shadowfen waits before a throne of glass. On the floor a vast ritual circle crawls with green light. Four hooded acolytes stand at rune circles around it, chanting in a hiss that echoes off the stone. On the dais, a tray of emerald vials glitters: the potions of transformation he promised you. The Grand Wizard smiles. 'You brought the book after all,' he says. 'The potions were never part of the bargain. Acolytes — begin the chorus. Rise, my dead.'"

**Goal:** defeat the **Grand Wizard of Shadowfen**. Break the Acolytes' chorus to drop his **Soul Ward**, weather his **Umbral Form**, and end the ritual before the crypt niches empty. Activate **Shadowfen — The Grand Wizard's Sanctum** when the party leaves Greymark by the north road.

### The room (one big battle map)
- **Entrance (south):** double doors at (1150–1350, y 1900) onto the carpet runner. Two guardian statues at (950,1790) and (1550,1790) flank the way in; two green braziers at (1050,1750) and (1450,1750).
- **Pillars:** six obsidian pillars at (650,650), (650,1050), (650,1450), (1850,650), (1850,1050) and (1850,1450). They block movement and line of sight and make Shadow Step anchors.
- **Ritual circle:** centred at (1250,1100). **Rune circles** at (1000,850), (1500,850), (1000,1350), (1500,1350) — the Acolytes' chant stations.
- **Crypt niches:** (350,750), (2150,750), (350,1350), (2150,1350) — a Zombie can rise in a free niche.
- **Dais & throne:** the tiered dais fills the north end (tiers end at y 650, 610 and 570); the Shadow Throne is at (1250,332). The **Grand Wizard starts at (1250,470)**.
- **Loot spots:** reading desk (480,430) — 2 rare Shadowfen tomes (150 gp); alchemy table (2020,430) — 4 potions of transformation + 2 potions of healing; tribute chest (2220,300) — 120 gp, Shadowfen signet, iron circlet (150 gp).
- **Other features:** north-wall Eye of Shadowfen stained-glass window; shadow mirror at (2262,1080); embalming slab at (228,1080); crates and cobwebs in the south corners.

### Starting positions and round flow
| Side | Tokens |
|---|---|
| Boss | Grand Wizard of Shadowfen at (1250,470) |
| Acolytes | 4 Shadowfen Acolytes on the four rune circles: (1000,850), (1500,850), (1000,1350), (1500,1350) |
| Zombies | 4 Zombies at (350,750), (2150,750), (650,1650), (1850,1650) — use the existing Zombie actor |
| Party | Through the south doors, on or below the carpet runner |

1. **Acolytes.** On its turn an Acolyte standing on its rune circle uses its action to **chant** (it must keep using its action each round). If fewer than 2 Acolytes are chanting, free Acolytes attack with *Shadow Flame* (+4, 60 ft, 1d8+2 necrotic) or *inflict wounds* (+4, 2d10 necrotic, 2 slots).
2. **Grand Wizard.** Acts on his initiative. Roll or assign initiative 20 for him so the fight opens before the party can burst him down.
3. **End of round.** If 2+ Acolytes are chanting and the Grand Wizard lives, **one Zombie rises in a free crypt niche** (max 4 raised this way). The Shadowfen Boss Battle macro's **End round** button does this automatically while Soul Ward is active.

### Soul Ward, the chorus and Umbral Form
- **Soul Ward (derived, not a separately tracked buff):** while **2 or more Acolytes chant** and the Grand Wizard is not defeated, his AC is **17** and any damage he takes is reduced by **5**. With 4 Acolytes the party must silence **3** to switch the ward off; with 3 (the 3-PC scaling) they must silence **2**.
- **Chant of Shadow:** ends if the Acolyte moves off its rune circle, is incapacitated, or stops. Killing or knocking out an Acolyte (22 HP, AC 12) ends it at once. Shoving an Acolyte off its circle ends the chant, but it can step back on with its movement and re-chant with its action on its turn.
- **Umbral Form (49 HP or fewer):** the Grand Wizard gains resistance to bludgeoning, piercing and slashing from nonmagical attacks, his Umbral Bolt becomes 3d6+3 necrotic, and he can't be grappled, restrained or knocked prone. Radiant damage, magic weapons and spells still work normally.
- **At 0 HP:** the Grand Wizard dies; the ritual collapses and **every remaining Zombie drops inert at the end of the round**. Award **2,400 XP** (2,200 with the 3-PC scaling). If the party flees through the south doors he does not follow beyond them.

### Boss actions cheat sheet
- **Umbral Bolt:** +7 ranged spell attack, 120 ft, 2d6+3 necrotic (3d6+3 in Umbral Form).
- **Staff of Shadowfen:** +7 melee spell attack, 5 ft, 1d6+3 necrotic.
- **Spellcasting (Int, DC 15, +7):** *magic missile* (1st, 4 slots), *shield* (1st, reaction), *hold person* / *misty step* / *web* (2nd, 3 slots), *vampiric touch* (3rd, 2 slots; heals half damage dealt), *animate dead* (already cast on these Zombies). Use the imported spell items; concentration and conditions are applied by hand.
- **Shadow Step (bonus action):** teleport up to 30 ft to a visible unoccupied space in dim light or darkness — the shadow mirror, beside braziers, behind pillars, inside the crypt niches (GM's ruling).
- **Legendary Resistance (2/day):** turn a failed save into a success.
- **Legendary Actions (2 per round; one at a time at the end of another creature's turn):** Umbral Bolt (1), Shadow Step (1), Dread Command (2 — a Zombie or Acolyte within 30 ft moves up to its speed or makes one attack as a reaction).
- **Pacing tip:** don't fire two Umbral Bolts every round. Mix in Shadow Step to escape melee and Dread Command to push Zombies onto the back line. At 3 PCs he has only 1 legendary action per round.

### Scaling
| Party | Grand Wizard HP | Acolytes | Starting Zombies | Legendary actions/round | Max raised |
|---|---:|---:|---:|---:|---:|
| 3 PCs | 80 | 3 (NW, NE, SW rune circles) | 2 at (350,750), (2150,750) | 1 | 2 |
| 4 PCs | 99 | 4 | 4 (as printed) | 2 | 4 |
| 5 PCs | 115 | 4 | 4 at start, +2 more at (1000,650) and (1500,650) on round 2 | 2 | 4 |

Set the boss token's HP to the scaled maximum before the fight and put the extra 5-PC Zombies in the crypt niches or in reserve. Full stat blocks are in `docs/encounters.md`.

### Running the Shadowfen Boss Battle macro
- The GM runs the macro once first to create the **"Shadowfen Boss Battle — State"** journal (Owner permission for players). Players can run it to see the shared progress; only the GM sees the buttons.
- **Boss phase:** Phase 1 — Grand Wizard / Phase 2 — Umbral Form (≤49 HP) / Defeated (0 HP). The chip and reminder text update; **Defeated** ends the Soul Ward and stops Zombie raising.
- **Acolytes:** each of the four rows has **Chanting** / **Silent** buttons. Set an Acolyte to Silent when it is killed, knocked out, shoved off its circle or stops chanting. Soul Ward shows **Active** while 2+ are Chanting (or **Down** at 0–1) and the reminder text explains the current AC and damage reduction.
- **End round:** advances the round and, if Soul Ward is active and fewer than 4 Zombies have risen, adds 1 to **Zombies risen** (place the Zombie token in a free crypt niche). **−1 risen / +1 risen** correct it by hand (for example if the party flees, you want a 5th corpse from the embalming slab, or you raised one outside the ritual).
- **Reset all progress** (click twice) clears rounds, acolytes, phase and risen count for a replay.

### Rewards
- **Potions of transformation (4):** on the alchemy table at (2020,430) — each works as a Potion of Polymorph (wolf, raven or serpent form; 1 hour, concentration).
- **Tribute chest (2220,300):** 120 gp in blackened Shadowfen coins, the Shadowfen signet ring and an iron circlet with an emerald (150 gp).
- **Reading desk (480,430):** 2 rare Shadowfen tomes (150 gp to a wizard or sage).
- **Staff of Shadowfen:** the boss's staff (uncommon; +1 to spell attacks, or a 1d6+1 necrotic melee spell attack — GM's choice).
- **The Sentient Spellbook:** now free of Shadowfen's claim. Decide whether it gloats, bargains, leaves, or stays with the party.

---

## 7. The Sentient Spellbook

The book is the party's objective and it never stops being a wildcard.

- **The bargain.** The party made a deal with the Grand Wizard of Shadowfen to steal the spellbook from Castle Mournwatch in return for potions of transformation. The spellbook has wiped their memory of the castle, so they do not remember how they got there. They wake in the Magic Room with their names and skills intact, the bargain, and the drive to carry the book out safely.
- **Destroying it fails the mission.** Do not let the party destroy it without consequence.
- **Help:** it floats quietly, points out routes, secret doors and traps, or casts *mage hand*, *shield*, *sleep*, *web* or *hold person* for the party.
- **Hinder:** it goes limp and heavy, refuses to move, shrieks or chants to wake guards, snuffs lights, or casts *ray of frost*, *sleep*, *web* or *hold person* on the party. It can withhold what it knows.
- **Stats** (use only if it turns on the party or the party attacks it): AC 15, HP 58, fly 30 ft (hover), INT 17, spell save DC 13. Full block in `docs/encounters.md`.
- **Pacing tip:** let it act once per scene at minimum. A help beat early and a hinder beat mid-castle keeps it interesting.

---

## 8. Encounter Summary

| Scene | Encounter | XP (adjusted) | Notes |
|---|---|---|---|
| Castle: Guard Hall | Watch Sergeant + 2 Guards | 500 | Medium. Wake on alarm or failed Stealth. |
| Castle: Armory | Animated Armor (1) | 200 | Easy. Add a Guard for Medium. |
| Castle: Crypt | Crypt Revenant | 700 | Hard (3 PCs), Medium (5 PCs). |
| Castle: Antichamber | Statue Sentinel (optional) | 450 | Medium (3 PCs). |
| Castle: Magic Room | Sentient Spellbook | — | Objective, not a fight unless the party makes it one. |
| Forest: Hunter's Gate | 2 Wolves | 150 | Easy. Add a third for 5 PCs. |
| Forest: Broken Bridge | Mossback (Ogre) | 450 | Medium (3 PCs). Toll or fight. |
| Forest: Tangled Hollow | 2 Giant Spiders | 600 | Medium (4 PCs). |
| Forest: Lantern Glade | Elowen (non-combat) | — | Only if attacked. |
| Forest: Warden's Gate | Hollow Warden (Awakened Tree) | 450 | Medium (3 PCs). Trial or combat. |
| Village: Greymark | 10 Zombies + Corpse-Cart Husk | 950 raw | Staged in 5 buildings: Medium–Hard per wave. 7 Zombies / Husk 45 HP for 3 PCs. |
| Sanctum: Shadowfen | Grand Wizard of Shadowfen + 4 Shadowfen Acolytes + 4 Zombies | 2,400 raw (4,800 adjusted) | Deadly finale by design. Acolytes chant (no damage) while Soul Ward holds. 3-PC scaling: 80 HP wizard, 3 Acolytes, 2 Zombies, 1 legendary action (2,200 raw). |

Budgets for 3–5 PCs are in `docs/encounters.md`.

---

## 9. Hazards and Resets

### How the automated hazards work (2.2.16)
- **Castle doors:** opening a trapped door posts a card for the character who opened it. The card does the save and damage.
- **Forest crossings:** a move that crosses a hazard line is stopped on the mover's client and a card is posted. A pass moves the token to the square it was heading for. A fail leaves the PC where they were.
- Each card records the result in chat. Each PC resolves each hazard once until a GM resets.
- Cards are posted by the player or GM who moved the token or opened the door.

### Resetting
- **All trap and crossing cards:** `game.castleMournwatch.resetHazards()` (GM). This deletes the hazard cards from chat so they can fire again.
- **Vault Seals:** GM Reset in the macro. It relocks the door and clears the sequence.
- **Lantern Glade:** GM Reset in the macro. It relocks the gate. It does not remove the Warden's Favor unless the GM clears it in the macro.
- **Forest Trail:** clear progress from the macro's GM tools.
- **Greymark Rescue:** "Reset all progress" in the macro's GM tools (click twice to confirm). Return surviving zombies and the shard to active by hand if you replay the scene.
- **Shadowfen Boss Battle:** "Reset all progress" in the macro's GM tools (click twice to confirm). Remove the boss, acolyte and zombie tokens (and any raised zombies) and restore the boss's HP if you replay the fight.

### Known gaps and manual steps
- **Forest fall damage** is not applied automatically. The GM applies it.
- **Stepping stones** use one check, not four.
- **Library pedestal** is GM-triggered.
- **Castle card buttons** lock after a roll on the local client only. If the card was posted by the GM, another player's client can still click Roll.
- **Perception checks** (secret doors, trap spotting, the snare) are rolled by the players. The module does not roll them.
- **Hollow Warden** and **Elowen** are narrative. There is no automatic combat or parley flow.
- The **Crypt Revenant's** max-HP reduction (Grave Touch) and **Spider Web** restraint are manual.
- **Greymark** rescue status, round pressure, zombie escalation, the Necrotic Shard and the building hazards (oil lamp, mill wheel, hot forge, barricades) are all resolved at the table; the Greymark Rescue macro is a shared progress tracker, not an automated combat or hazard system.
- **Shadowfen** boss abilities (Soul Ward's AC/damage reduction, Umbral Form, legendary actions, Spellcasting, Shadow Step and Dread Command), Acolyte chanting and Zombie raising are resolved at the table; the Shadowfen Boss Battle macro is a shared tracker (it derives Soul Ward from the Chanting/Silent buttons and counts Zombies raised on End round). It does not change actor HP, AC or tokens.

---

## 10. Troubleshooting

| Symptom | Fix |
|---|---|
| A door will not open after a solve | The GM client is offline or the door's puzzle flag is missing. Open it by hand. Check the GM console for errors. |
| A trap card does not appear | The opening user has no assigned character. Assign one in the user settings, then reset hazards and retry. |
| A PC's move stops with a card and nothing happens | Ask the owner to click Roll. The owner must be the character's owner. |
| A player cannot run a macro | Give them the Use Script Macros permission. |
| Journal permissions missing | Re-run the macro once as GM. |
| Actors have 0 spell slots | Re-import the actors with **Replace**, or set the slot override on the Spellcasting tab. |
| Tokens will not move or stack on one square | Move them one at a time. Each PC needs its own square at the start. |
| Scenes look black for players | Check the scene's default ownership is Observer. |
| Deprecation warnings in the console | Expected on Foundry v14 and not module defects. |

---

## 11. Session Checklist

**Before:**
- [ ] Module on version 2.4.0 (or the latest release), imported with Replace if upgrading.
- [ ] If running Part 3, import the Greymark scene, Greymark Rescue macro and Part 3 actors with Replace if upgrading.
- [ ] If running Part 4, import the Shadowfen scene, Shadowfen Boss Battle macro and the Part 4 actors (Grand Wizard of Shadowfen, Shadowfen Acolyte, Zombie) with Replace if upgrading.
- [ ] Macros run once as GM; state journals exist.
- [ ] Players have Use Script Macros.
- [ ] PCs have assigned characters.
- [ ] Spellbook actor has spell slots.
- [ ] Party knows the bargain: steal the spellbook for the Grand Wizard of Shadowfen in return for potions of transformation. The spellbook wiped their memory of the castle, so they do not remember how they got there.
- [ ] GM plans the spellbook's first help and hinder beats.

**During:**
- [ ] Castle: Magic Room start, then the route. Track which traps have fired.
- [ ] Library pedestal: run `pedestalTrap` when the book is lifted.
- [ ] Vault: optional. Wrong seal order wakes the Guard Hall.
- [ ] Forest scenes in order. Use Forest Trail "Go to" to move everyone.
- [ ] Mossback's riddle answer and Brina's rhyme: confirm the lantern order matches.
- [ ] Lantern Glade: Fox → Owl → Stag.
- [ ] Warden's Gate: favor, trial or combat.
- [ ] Greymark: run Greymark Rescue as GM once, stage the zombies, track the 12 villagers and resolve the Necrotic Shard.
- [ ] Shadowfen: set the scaled boss HP, place the Grand Wizard (1250,470), Acolytes on the four rune circles and starting Zombies; run Shadowfen Boss Battle as GM once. Mark each Acolyte Chanting/Silent, set the boss phase, and use End round so raised Zombies are counted. Remember: 2+ chanters = Soul Ward (AC 17, −5 damage); Umbral Form at 49 HP; all Zombies drop when the boss dies.

**After:**
- [ ] Note what the party kept and what they lost, including the Greymark rescue score and the Shadowfen outcome.
- [ ] Reset hazards, the Forest Trail, Greymark Rescue and Shadowfen Boss Battle for the next session, or keep them as they stand.
