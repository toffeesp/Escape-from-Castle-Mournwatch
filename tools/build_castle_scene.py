import json, math, random, re, string
from pathlib import Path

random.seed(5)

# Flag scope is the module id: Foundry only accepts getFlag/setFlag scopes of
# core, world, the system id or an active module id.
SCOPE = "escape-from-castle-mournwatch"

def uid():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=16))

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
INK = "#141210"
STONE = "#4f4842"
STONE_HI = "#6e665d"
WOOD = "#6b4423"
WOOD_DK = "#3e2713"
WOOD_LINE = "#22150a"
METAL = "#5b6068"
METAL_DK = "#25282d"
CLOTH = "#6e1c1c"
GOLD = "#c9a24a"
TEXT = "#f3e9d2"
TITLE = "#ecd9a0"

# ---------------------------------------------------------------------------
# Spaces. Rooms are 50% larger than the original layout. Every room, corridor and
# door edge sits on a grid line (multiple of 100); corridors are exactly 1 square wide.
# ---------------------------------------------------------------------------
SPACES = {
    "library":    (0, 300, 900, 1200),
    "vault":      (0, 1200, 900, 2100),
    "w_lib":      (900, 800, 1100, 900),
    "w_vault":    (900, 1400, 1100, 1500),
    "hall":       (1100, 700, 2300, 1600),
    "e_guard":    (2300, 1000, 2500, 1100),
    "e_armory":   (2300, 1400, 2500, 1500),
    "secret":     (900, 500, 2500, 600),
    "crypt":      (1300, 100, 2100, 500),
    "crypt_e":    (2100, 100, 2500, 200),
    "antichamber": (2500, 0, 3400, 400),
    "magic":      (3400, 0, 4600, 400),
    "guard":      (2500, 500, 3400, 1400),
    "armory":     (2500, 1400, 3400, 2300),
    "s_entrance": (1600, 1600, 1700, 1900),
    "entrance":   (1400, 1900, 2000, 2400),
}

# Room decor and room notes are authored in the original coordinates and mapped
# into the enlarged layout: (original rect) -> new origin, scaled by SCALE.
SCALE = 1.5
ROOM_MAP = [
    ((0, 400, 600, 1000), (0, 300)),          # library
    ((0, 1000, 600, 1600), (0, 1200)),        # vault
    ((800, 600, 1600, 1200), (1100, 700)),    # hall
    ((1800, 400, 2400, 1000), (2500, 500)),   # guard
    ((1800, 1000, 2400, 1600), (2500, 1400)), # armory
    ((1000, 1500, 1400, 1800), (1400, 1900)), # entrance
    ((950, 200, 1450, 450), (1300, 100)),     # crypt
]

def _room_at(x, y, margin=0):
    best = None
    for (x1, y1, x2, y2), origin in ROOM_MAP:
        dx = max(x1 - x, 0, x - x2)
        dy = max(y1 - y, 0, y - y2)
        dist = math.hypot(dx, dy)
        if best is None or dist < best[0]:
            best = (dist, (x1, y1), origin)
    if best[0] > margin:
        raise ValueError(f"point ({x},{y}) is not inside a room")
    return best[1], best[2]

def _num(v):
    return int(v) if float(v).is_integer() else round(v, 2)

def MAP(x, y):
    (ox, oy), (nx, ny) = _room_at(x, y)
    return _num(nx + (x - ox) * SCALE), _num(ny + (y - oy) * SCALE)

def _rect_text(key):
    x1, y1, x2, y2 = SPACES[key]
    return f"({x1},{y1})-({x2},{y2})"

LIB = SPACES["library"]
VAU = SPACES["vault"]
HAL = SPACES["hall"]
GUA = SPACES["guard"]
ARM = SPACES["armory"]
ENT = SPACES["entrance"]

# ---------------------------------------------------------------------------
# Document builders
# ---------------------------------------------------------------------------
def wall(x1, y1, x2, y2, door=0, ds=0, flags=None):
    return {
        "light": 20, "sight": 20, "sound": 20, "move": 20,
        "c": [x1, y1, x2, y2], "_id": uid(), "dir": 0,
        "door": door, "ds": ds,
        "threshold": {"light": None, "sight": None, "sound": None, "attenuation": False},
        "flags": flags or {}
    }

def shape_rect(w, h):
    return {"type": "r", "width": w, "height": h, "radius": None, "points": []}

def shape_ellipse(w, h):
    return {"type": "e", "width": w, "height": h, "radius": None, "points": []}

def shape_poly(points):
    xs, ys = points[0::2], points[1::2]
    return {"type": "p", "width": max(xs) - min(xs), "height": max(ys) - min(ys),
            "radius": None, "points": points}

def drawing(shape, x, y, text="", fill="#000000", fill_alpha=0.0,
            stroke="#000000", stroke_width=0, font_size=13,
            text_color=TEXT, hidden=False, fill_type=1, stroke_alpha=1.0,
            font="Signika"):
    return {
        "_id": uid(), "author": "GM00000000000000", "shape": shape,
        "x": x, "y": y, "z": 0, "rotation": 0, "bezierFactor": 0,
        "fillType": fill_type, "fillColor": fill, "fillAlpha": fill_alpha,
        "strokeWidth": stroke_width, "strokeColor": stroke, "strokeAlpha": stroke_alpha,
        "texture": None, "text": text, "fontFamily": font,
        "fontSize": font_size, "textColor": text_color, "textAlpha": 1,
        "hidden": hidden, "locked": True, "flags": {},
        "interface": False, "elevation": 0, "sort": 0
    }

def rect(x, y, w, h, fill, stroke=WOOD_LINE, alpha=1.0, sw=2, text="", fs=13, tc=TEXT, hidden=False):
    return drawing(shape_rect(w, h), x, y, text, fill, alpha, stroke, sw, fs, tc, hidden)

def ellipse(x, y, w, h, fill, stroke=WOOD_LINE, alpha=1.0, sw=2, text="", fs=13, tc=TEXT, hidden=False):
    return drawing(shape_ellipse(w, h), x, y, text, fill, alpha, stroke, sw, fs, tc, hidden)

def outline(x, y, w, h, stroke, sw=2, alpha=1.0, ell=False, hidden=False):
    shape = shape_ellipse(w, h) if ell else shape_rect(w, h)
    return drawing(shape, x, y, "", "#000000", 0.0, stroke, sw, hidden=hidden,
                   fill_type=0, stroke_alpha=alpha)

def line(x1, y1, x2, y2, color, width, alpha=1.0):
    x, y = min(x1, x2), min(y1, y2)
    return drawing(shape_poly([x1 - x, y1 - y, x2 - x, y2 - y]), x, y, "",
                   "#000000", 0.0, color, width, fill_type=0, stroke_alpha=alpha)

def polygon(pts, fill, alpha=1.0, stroke="#000000", sw=0):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x, y = min(xs), min(ys)
    rel = []
    for px, py in pts:
        rel += [px - x, py - y]
    return drawing(shape_poly(rel), x, y, "", fill, alpha, stroke, sw,
                   fill_type=1 if alpha > 0 else 0)

def label(text, x, y, w, h, fs=13, tc=TEXT, hidden=False, font="Signika"):
    return drawing(shape_rect(w, h), x, y, text, "#000000", 0.0, "#000000", 0,
                   fs, tc, hidden, fill_type=0, font=font)

def plaque(text, x, y, w, h=34):
    return drawing(shape_rect(w, h), x, y, text, "#1b1712", 0.85, GOLD, 2,
                   22, TITLE, font="Modesto Condensed")

def gm_note(note):
    text = f"{note['title']}\n\n{note['read']}\n\nGM: {note['gm']}"
    d = rect(note["x"], note["y"], note["w"], note["h"], "#0d0c0b",
             stroke="#b28cff", alpha=0.94, sw=2, text=text, fs=11,
             tc="#e8dcc0", hidden=True)
    d["flags"][SCOPE] = {"gmNote": True, "room": note["key"]}
    return d

def light(x, y, dim, bright, color, anim="torch", alpha=0.5, speed=3, intensity=3):
    return {
        "_id": uid(), "x": x, "y": y, "elevation": 0, "rotation": 0,
        "walls": True, "vision": False,
        "config": {
            "negative": False, "priority": 0, "alpha": alpha, "angle": 360,
            "bright": bright, "dim": dim, "color": color, "coloration": 1,
            "attenuation": 0.5, "luminosity": 0.5, "saturation": 0, "contrast": 0,
            "shadows": 0,
            "animation": {"type": anim, "speed": speed, "intensity": intensity, "reverse": False},
            "darkness": {"min": 0, "max": 1}
        },
        "hidden": False, "flags": {}
    }

def exterior_segments(rects):
    xs = sorted({v for r in rects.values() for v in (r[0], r[2])})
    ys = sorted({v for r in rects.values() for v in (r[1], r[3])})

    def inside(x, y):
        return any(x1 <= x < x2 and y1 <= y < y2 for x1, y1, x2, y2 in rects.values())

    raw = []
    for x in xs:
        for i in range(len(ys) - 1):
            a, b = ys[i], ys[i + 1]
            if inside(x - 0.5, (a + b) / 2) != inside(x + 0.5, (a + b) / 2):
                raw.append((x, a, x, b))
    for y in ys:
        for i in range(len(xs) - 1):
            a, b = xs[i], xs[i + 1]
            if inside((a + b) / 2, y - 0.5) != inside((a + b) / 2, y + 0.5):
                raw.append((a, y, b, y))

    vert, horz = {}, {}
    for x1, y1, x2, y2 in raw:
        if x1 == x2:
            vert.setdefault(x1, []).append((min(y1, y2), max(y1, y2)))
        else:
            horz.setdefault(y1, []).append((min(x1, x2), max(x1, x2)))

    merged = []
    for x, iv in vert.items():
        iv.sort()
        cur = None
        for a, b in iv:
            if cur and a <= cur[1]:
                cur = (cur[0], max(cur[1], b))
            else:
                if cur:
                    merged.append((x, cur[0], x, cur[1]))
                cur = (a, b)
        if cur:
            merged.append((x, cur[0], x, cur[1]))
    for y, iv in horz.items():
        iv.sort()
        cur = None
        for a, b in iv:
            if cur and a <= cur[1]:
                cur = (cur[0], max(cur[1], b))
            else:
                if cur:
                    merged.append((cur[0], y, cur[1], y))
                cur = (a, b)
        if cur:
            merged.append((cur[0], y, cur[1], y))
    return merged

# ---------------------------------------------------------------------------
# Walls
# ---------------------------------------------------------------------------
TRAP_FLAGS = {
    SCOPE: {
        "trap": "Poison needle trap on vault exit door to Great Hall",
        "trapDetail": "DC 15 Perception to spot; DC 15 Thieves' Tools to disable; Trigger: open door; Effect: 2d6 poison damage (DC 15 Constitution save).",
        "trapped": True
    }
}

POISON_TRAP_DETAIL = "DC 15 Perception to spot; DC 15 Thieves' Tools to disable; Trigger: open door; Effect: 2d6 poison damage (DC 15 Constitution save)."

def poison_trap(where):
    return {SCOPE: {"trap": f"Poison needle trap on {where}", "trapDetail": POISON_TRAP_DETAIL, "trapped": True}}

SECRET_DOOR_FLAGS = {
    SCOPE: {
        "secret": True,
        "name": "Hidden passage between Library and Guard Hall",
        "secretDetail": "DC 15 Perception to spot from either side. GM-only secret door; toggle it when found."
    }
}

CRYPT_DOOR_FLAGS = {
    SCOPE: {
        "cryptDoor": True,
        "name": "Crypt door",
        "cryptDetail": "Iron-bound door from the secret corridor into the crypt."
    }
}

PUZZLE_ID = "seals-of-three-lights"
SOLUTION = ["sun", "moon", "star"]

VAULT_DOOR_FLAGS = {
    SCOPE: {
        "locked": True,
        "puzzle": PUZZLE_ID,
        "puzzleDetail": "Set the three rune seals in the order Dawn (Sun), Dusk (Moon), Guide (Star) to unlock this door.",
    }
}

ROOM_NOTES = [
    {
        "key": "entrance",
        "title": "Entrance Hall",
        "read": "Dust hangs in a narrow hall of worn stone. Stone guardians flank the sealed inner door; benches and a coat stand line the walls. Arrival banners and a shield crest hang above the benches. Cold air seeps under tall oak doors in the south wall.",
        "gm": "ESCAPE GOAL. Get the Sentient Spellbook out through the south doors (1600,2400)-(1700,2400), which open onto the Mournwatch Wood and start Part 2. The party reaches them by the north door from the Great Hall. That north door (1600,1900)-(1700,1900) is trapped with a poison needle (DC 15 Perception to spot, DC 15 Thieves' Tools to disable, 2d6 poison, DC 15 Constitution save). The spellbook helps or hinders as it sees fit on the way out. No other encounter. Statues are decoration, not creatures. Shield crest shows the house arms.",
        "x": 1030, "y": 1645, "w": 340, "h": 120
    },
    {
        "key": "great-hall",
        "title": "Great Hall",
        "read": "Two long tables sit beneath chandeliers. A gold-trimmed throne faces the hearth; a bookcase stands along the west wall. Paired banners and a shield crest hang above the tables.",
        "gm": "Central hub on the escape route. West doors lead to the Library and Vault corridors, east doors to Guard Hall and Armory, south to the Entrance Hall. The lord holds court here. Orders plaque names the two watches. The party brings the spellbook through here to the Entrance Hall.",
        "x": 1170, "y": 1000, "w": 400, "h": 130
    },
    {
        "key": "library",
        "title": "Library",
        "read": "Shelves climb to the ceiling. A reading table and desk sit under candlelight; an open spellbook rests on a tiered stone pedestal. A faded tapestry and a catalog plaque hang on the walls.",
        "gm": "Escape route option: the party can leave through the hidden east door to the secret passage (DC 15 Perception) or the Great Hall. The open spellbook on this pedestal is an ordinary book of three first-level spells, not the Sentient Spellbook from the Magic Room. Lifting it from the pedestal triggers a poison needle (DC 15 Perception to spot, DC 15 Thieves' Tools to disable, 2d6 poison, DC 15 Constitution save). South door leads to the Vault. East exit to the Great Hall (1100,800)-(1100,900) is untrapped. A hidden east door opens to the secret Guard Hall passage (DC 15 Perception). Catalog plaque marks the restricted shelf.",
        "x": 40, "y": 880, "w": 520, "h": 110
    },
    {
        "key": "vault",
        "title": "Vault",
        "read": "Coin chests and a layered gold pile glow in the lamplight. A strongbox and gem casket sit near the south wall. Three rune plates mark the floor. A coin relief and dust-covered ledger hang on the walls.",
        "gm": "Optional: not on the escape route. East exit to the Great Hall is trapped. Runes open the inner chamber in Sun, Moon, Star order. A wrong order triggers an alarm. Ledger records deposits only.",
        "x": 40, "y": 1510, "w": 520, "h": 120
    },
    {
        "key": "guard-hall",
        "title": "Guard Hall",
        "read": "A notched banner hangs over racks of spears and round shields. A table holds mugs and scattered cards; an iron-banded chest rests by the bench. A blue tapestry and duty roster hang near the shield rack.",
        "gm": "Escape route: the party passes through with the spellbook from the secret passage (hidden east door, DC 15 Perception) to the east corridor and the Great Hall. Off-duty guards: a Watch Sergeant and 2 Guards (see docs/encounters.md) are resting here. They wake and fight if the Vault alarm sounds, the Armory suit activates, or the party fails a group Stealth check against their passive Perception (12); a spellbook that hinders the party may wake them too. The chest holds 20 gp and a duty roster. South door leads to the Armory. A hidden west door opens to the secret Library passage (DC 15 Perception). Roster lists the watches.",
        "x": 1830, "y": 860, "w": 420, "h": 120
    },
    {
        "key": "armory",
        "title": "Armory",
        "read": "Weapons, armor stands, a forge and an anvil fill the room. Crates and barrels crowd the west wall; a straw dummy bears a target ring. A forge crest and tool board hang on the walls.",
        "gm": "Optional: not on the escape route. Forge is cold. Lifting the masterwork blade from the workbench animates an Animated Armor suit (see docs/encounters.md), which fights until destroyed. The workbench holds tools and a masterwork blade. West door leads to the Guard Hall. Tool board lists the masterwork blade.",
        "x": 1880, "y": 1440, "w": 460, "h": 120
    },
    {
        "key": "crypt",
        "title": "Crypt",
        "read": "Stone coffins lie in cold alcoves. Bone piles and skull niches line the walls, and pale flames gutter in the dark. A funerary relief marks the north wall.",
        "gm": "Escape route: with the spellbook, the party enters from the Antichamber through the east door (2100,100)-(2100,200), and leaves by the secret Library–Guard Hall passage through the door at (1600,500)-(1700,500). Three coffins hold former lords; the central lid is loose and hides a stamped signet ring. Funerary relief points to that coffin. Lifting the signet ring wakes the Crypt Revenant from the central coffin (see docs/encounters.md); it fights until destroyed, or retreats into its coffin if the ring is put back. Passing through without touching the coffins is safe.",
        "x": 980, "y": 230, "w": 420, "h": 130
    }
]

NEW_ROOM_NOTES = [
    {
        "key": "magic-room",
        "title": "Magic Room",
        "read": "You wake on cold flagstones inside a great ring of violet sigils. Your name is still yours, and one certainty survives the fog in your mind: you made a bargain with the Grand Wizard of Shadowfen to steal the spellbook in this castle in return for potions of transformation. The spellbook has wiped every memory of the castle itself from your mind, including how you got in. Faint light pulses from the ring. At the centre, an open spellbook hovers above a stone lectern, its pages turning though no air moves, and it is watching you. It is the book you came to steal, and it must be carried out of this place safely.",
        "gm": "PARTY START. The adventurers begin here with no memory of Castle Mournwatch: the Sentient Spellbook has wiped it from their minds, so they do not remember how they got in, the castle layout, or the way out. Their names and skills remain. They do remember the bargain that brought them here: they made a deal with the Grand Wizard of Shadowfen to steal the Sentient Spellbook from Castle Mournwatch in return for potions of transformation. Their mission is to get the spellbook out of the castle safely, through the Entrance Hall south doors and on into the Mournwatch Wood (Part 2), to claim the potions. It is a Sentient Spellbook (see docs/encounters.md), awake and watching from the start. It is not a fight to the death unless the party makes it one — destroying it fails the mission. Play it as a willful, ancient intelligence that helps or hinders as it sees fit: it may cast spells, share what it knows, keep quiet or distract enemies, or refuse to move, cry out, make noise and turn its magic on the party. It can leave the room with them: it floats along if willing, or can be carried if not. Dead end: the only exit is the west door to the Antichamber, then the crypt passage, the Crypt, the secret corridor, Guard Hall or Library, the Great Hall and the Entrance Hall.",
        "x": 3420, "y": 110, "w": 340, "h": 120
    },
    {
        "key": "antichamber",
        "title": "Antichamber",
        "read": "A narrow chamber of bare stone with no decoration beyond four wizard statues, one in each corner. Each holds a staff and wears a pointed hat, and each faces the centre of the room.",
        "gm": "Escape route from the Magic Room with the spellbook. The party leaves east to west, through the room's west door and the crypt passage to the Crypt. Each statue's staff is a trigger: touching one animates a Statue Sentinel (see docs/encounters.md), and only one moves at a time. Walking past without touching a staff is safe. The spellbook may help here or make things worse, as it sees fit.",
        "x": 2530, "y": 90, "w": 300, "h": 120
    }
]

walls = []
inner_wall_lines = []
door_lines = []
pillars = []

def solid(x1, y1, x2, y2, visible=True):
    walls.append(wall(x1, y1, x2, y2))
    if visible:
        inner_wall_lines.append((x1, y1, x2, y2))

def door(x1, y1, x2, y2, flags=None, kind=1, ds=0):
    walls.append(wall(x1, y1, x2, y2, door=kind, ds=ds, flags=flags))
    door_lines.append((x1, y1, x2, y2, flags, kind))

def pillar(cx, cy, r=12):
    walls.append(wall(cx-r, cy-r, cx+r, cy-r))
    walls.append(wall(cx+r, cy-r, cx+r, cy+r))
    walls.append(wall(cx+r, cy+r, cx-r, cy+r))
    walls.append(wall(cx-r, cy+r, cx-r, cy-r))
    pillars.append((cx, cy, r))

exterior = exterior_segments(SPACES)
# Main entrance splits the south wall of the Entrance Hall.
ENT_X1, ENT_Y1, ENT_X2, ENT_Y2 = SPACES["entrance"]
exterior = [s for s in exterior if not (s[1] == s[3] == ENT_Y2 and ENT_X1 <= s[0] and s[2] <= ENT_X2)]
solid(1400, 2400, 1600, 2400)
door(1600, 2400, 1700, 2400)
solid(1700, 2400, 2000, 2400)
for x1, y1, x2, y2 in exterior:
    solid(x1, y1, x2, y2)

# Library <-> Vault
solid(0, 1200, 300, 1200)
door(300, 1200, 400, 1200)
solid(400, 1200, 900, 1200)

# Guard Hall <-> Armory
solid(2500, 1400, 2900, 1400)
door(2900, 1400, 3000, 1400)
solid(3000, 1400, 3400, 1400)

# Library east wall: secret passage mouth, regular corridor
door(900, 500, 900, 600, flags=SECRET_DOOR_FLAGS, kind=2)
door(900, 800, 900, 900)

# Vault east wall: regular corridor, trapped exit door
door(900, 1400, 900, 1500, flags=TRAP_FLAGS)

# Crypt south wall: door from the secret corridor
solid(1300, 500, 1600, 500)
door(1600, 500, 1700, 500, flags=CRYPT_DOOR_FLAGS)
solid(1700, 500, 2100, 500)

# Crypt east door: passage to the Antichamber, then the Magic Room
door(2100, 100, 2100, 200)
door(2500, 100, 2500, 200)
solid(3400, 0, 3400, 100)
door(3400, 100, 3400, 200)
solid(3400, 200, 3400, 400)

# Great Hall west wall: two corridor mouths
door(1100, 800, 1100, 900)
door(1100, 1400, 1100, 1500)

# Great Hall east wall: two corridor mouths
door(2300, 1000, 2300, 1100)
door(2300, 1400, 2300, 1500)

# Guard and Armory west walls: secret passage mouth, regular corridor
door(2500, 500, 2500, 600, flags=SECRET_DOOR_FLAGS, kind=2)
door(2500, 1000, 2500, 1100)
door(2500, 1400, 2500, 1500)

# Great Hall -> Entrance Hall corridor
door(1600, 1600, 1700, 1600)
door(1600, 1900, 1700, 1900, flags=poison_trap("Entrance Hall north door"))

# Inner vault: a 4x2 square chamber on grid lines; its door is one square wide
IV_X1, IV_Y1, IV_X2, IV_Y2 = 200, 1600, 600, 1800
IV_DX1, IV_DX2 = 300, 400
solid(IV_X1, IV_Y1, IV_X2, IV_Y1)
solid(IV_X1, IV_Y1, IV_X1, IV_Y2)
solid(IV_X2, IV_Y1, IV_X2, IV_Y2)
solid(IV_X1, IV_Y2, IV_DX1, IV_Y2)
door(IV_DX1, IV_Y2, IV_DX2, IV_Y2, flags=VAULT_DOOR_FLAGS, ds=2)  # locked until the seals are solved
solid(IV_DX2, IV_Y2, IV_X2, IV_Y2)

# ---------------------------------------------------------------------------
# Drawings
# ---------------------------------------------------------------------------
drawings = []
lights = []

# Keep shadow
for x1, y1, x2, y2 in exterior:
    drawings.append(line(x1 + 14, y1 + 14, x2 + 14, y2 + 14, "#000000", 20, alpha=0.5))

CORRIDOR_FLOORS = {
    "w_lib":      SPACES["w_lib"] + ("#2d2a26",),
    "w_vault":    SPACES["w_vault"] + ("#2d2a26",),
    "e_guard":    SPACES["e_guard"] + ("#2d2a26",),
    "e_armory":   SPACES["e_armory"] + ("#2d2a26",),
    "secret":     SPACES["secret"] + ("#241d2a",),
    "s_entrance": SPACES["s_entrance"] + ("#2d2a26",),
    "crypt_e":    SPACES["crypt_e"] + ("#2d2a26",),
}
for x1, y1, x2, y2, c in CORRIDOR_FLOORS.values():
    drawings.append(rect(x1, y1, x2 - x1, y2 - y1, c, stroke="#000000", sw=0))

# Everything from here to the "end of room decor" marker is authored in the
# original room coordinates and remapped into the enlarged rooms afterwards.
room_decor_start = len(drawings)
room_light_start = len(lights)

FLOORS = {
    "library":    (0, 400, 600, 600, "#3d2b1f"),
    "vault":      (0, 1000, 600, 600, "#2a2733"),
    "hall":       (800, 600, 800, 600, "#4a4038"),
    "guard":      (1800, 400, 600, 600, "#393a3f"),
    "armory":     (1800, 1000, 600, 600, "#33373a"),
}
for x, y, w, h, c in FLOORS.values():
    drawings.append(rect(x, y, w, h, c, stroke="#000000", sw=0))
FLOOR_FILL_AT = len(drawings)

for py in range(425, 1000, 25):
    drawings.append(line(0, py, 600, py, "#000000", 1, alpha=0.3))
for py in range(225, 450, 25):
    drawings.append(line(950, py, 1450, py, "#000000", 1, alpha=0.25))
for px in range(975, 1450, 50):
    drawings.append(line(px, 200, px, 450, "#000000", 1, alpha=0.2))
for px in range(850, 1600, 50):
    drawings.append(line(px, 600, px, 1200, "#000000", 1, alpha=0.18))
for py in range(650, 1200, 50):
    drawings.append(line(800, py, 1600, py, "#000000", 1, alpha=0.18))

SHOW_LABELS = True
deco = random.Random(42)

BOOK_COLORS = ["#7a2e22", "#2e4a6b", "#3c5a2e", "#6b5a2e", "#4a2e5a",
               "#8a6a3a", "#5a1f1f", "#2e5a5a", "#6b3a1f", "#3a3a5a"]
PAPER = "#e6dcc3"
STEEL = "#c3c9d1"
STRAW = "#b8964a"

def shade(c, f):
    c = c.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (int(v + (255 - v) * f) for v in (r, g, b))
    else:
        r, g, b = (int(v * (1 + f)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"

def add(*items):
    drawings.extend(items)

def rotated(d, deg):
    d["rotation"] = deg
    return d

def shadow(x, y, w, h, ell=False, off=4, alpha=0.35):
    make = ellipse if ell else rect
    add(make(x + off, y + off, w, h, "#000000", stroke="#000000", sw=0, alpha=alpha))

def caption(text, x, y, w=90):
    if SHOW_LABELS:
        add(label(text, x, y, w, 16, fs=11, tc="#e8dcc0"))

def grain(x, y, w, h, color, step=9, alpha=0.45):
    if w >= h:
        for gy in range(int(y + step), int(y + h - 3), step):
            add(line(x + 4, gy, x + w - 4, gy, color, 1, alpha))
    else:
        for gx in range(int(x + step), int(x + w - 3), step):
            add(line(gx, y + 4, gx, y + h - 4, color, 1, alpha))

def wood_top(x, y, w, h, fill=WOOD):
    shadow(x, y, w, h)
    add(rect(x, y, w, h, fill, stroke=WOOD_LINE, sw=2))
    grain(x, y, w, h, shade(fill, -0.4))
    add(outline(x + 3, y + 3, w - 6, h - 6, shade(fill, 0.25), 1, 0.6))

# --- small props -----------------------------------------------------------
def plate(cx, cy, d=14):
    add(ellipse(cx - d / 2, cy - d / 2, d, d, "#d9d1c0", stroke="#6b6356", sw=1))
    add(outline(cx - d / 4, cy - d / 4, d / 2, d / 2, "#a89f8e", 1, 0.8, ell=True))

def goblet(cx, cy):
    add(ellipse(cx - 4, cy - 4, 8, 8, "#d4af37", stroke="#7a5c12", sw=1))
    add(ellipse(cx - 2, cy - 2, 4, 4, "#5a1020", stroke="#000000", sw=0))

def mug(cx, cy):
    add(ellipse(cx - 5, cy - 5, 10, 10, "#8a8f96", stroke="#3a3d42", sw=1))
    add(ellipse(cx - 3, cy - 3, 6, 6, "#c9a24a", stroke="#000000", sw=0, alpha=0.8))

def candle(cx, cy):
    add(ellipse(cx - 5, cy - 5, 10, 10, "#b8a888", stroke="#5a4a2a", sw=1))
    add(ellipse(cx - 3, cy - 3, 6, 6, "#f2e6c8", stroke="#000000", sw=0))
    add(ellipse(cx - 1.5, cy - 1.5, 3, 3, "#ffb347", stroke="#000000", sw=0))

def book(x, y, w, h, color, rot=0):
    add(rotated(rect(x, y, w, h, color, stroke=shade(color, -0.55), sw=1), rot))

def paper(x, y, w, h, rot=0):
    add(rotated(rect(x, y, w, h, PAPER, stroke="#9a8f78", sw=1), rot))

def coin(cx, cy, d=6):
    add(ellipse(cx - d / 2, cy - d / 2, d, d, "#f0cf5a", stroke="#8a6a12", sw=1))

# --- seating ---------------------------------------------------------------
def chair(cx, cy, facing="s"):
    shadow(cx - 10, cy - 10, 20, 20, off=3)
    add(rect(cx - 10, cy - 10, 20, 20, "#7a5230", stroke=WOOD_LINE, sw=2))
    add(rect(cx - 6, cy - 6, 12, 12, "#6e1c1c", stroke="#000000", sw=0, alpha=0.9))
    back = {
        "s": (cx - 11, cy - 14, 22, 6),
        "n": (cx - 11, cy + 8, 22, 6),
        "e": (cx - 14, cy - 11, 6, 22),
        "w": (cx + 8, cy - 11, 6, 22),
    }[facing]
    add(rect(*back, WOOD_DK, stroke=WOOD_LINE, sw=2))

def stool(cx, cy, d=20):
    shadow(cx - d / 2, cy - d / 2, d, d, ell=True, off=3)
    add(ellipse(cx - d / 2, cy - d / 2, d, d, "#7a5230", stroke=WOOD_LINE, sw=2))
    add(outline(cx - d / 2 + 4, cy - d / 2 + 4, d - 8, d - 8, shade("#7a5230", 0.25), 1, 0.7, ell=True))

def bench(x, y, w, h):
    shadow(x, y, w, h)
    add(rect(x, y, w, h, WOOD, stroke=WOOD_LINE, sw=2))
    if w >= h:
        add(line(x + 2, y + h / 2, x + w - 2, y + h / 2, WOOD_LINE, 2, 0.8))
    else:
        add(line(x + w / 2, y + 2, x + w / 2, y + h - 2, WOOD_LINE, 2, 0.8))
    add(outline(x + 3, y + 3, w - 6, h - 6, shade(WOOD, 0.25), 1, 0.5))

def throne(x, y, w, h):
    shadow(x - 4, y - 4, w + 8, h + 8, off=5, alpha=0.45)
    add(rect(x - 4, y - 4, w + 8, h + 8, "#3a2a1a", stroke=GOLD, sw=1, alpha=0.8))
    add(rect(x + w - 12, y, 12, h, WOOD_DK, stroke=GOLD, sw=2))
    add(rect(x + 4, y + 10, w - 16, h - 20, "#7a1f1f", stroke=GOLD, sw=2))
    add(outline(x + 8, y + 14, w - 24, h - 28, GOLD, 1, 0.5))
    add(rect(x, y + 2, w - 12, 8, WOOD_DK, stroke=GOLD, sw=1))
    add(rect(x, y + h - 10, w - 12, 8, WOOD_DK, stroke=GOLD, sw=1))
    for fy in (y - 2, y + h - 6):
        add(ellipse(x + w - 10, fy, 8, 8, "#d4af37", stroke="#7a5c12", sw=1))
    caption("Throne", x - 30, y + h + 6, w + 60)

# --- tables ----------------------------------------------------------------
def table(x, y, w, h, settings=(), goblets=(), candles=(), fill=WOOD):
    wood_top(x, y, w, h, fill)
    for px, py in settings:
        plate(px, py)
    for gx, gy in goblets:
        goblet(gx, gy)
    for cx, cy in candles:
        candle(cx, cy)

def desk(x, y, w, h):
    wood_top(x, y, w, h, "#5e3a1d")
    paper(x + 12, y + 10, 22, 28, rot=-8)
    paper(x + 30, y + 14, 22, 28, rot=6)
    book(x + w - 36, y + 8, 22, 16, "#2e4a6b")
    book(x + w - 34, y + 26, 20, 14, "#7a2e22", rot=10)
    add(ellipse(x + 60, y + h - 18, 9, 9, "#141414", stroke="#555555", sw=1))
    add(line(x + 66, y + h - 20, x + 78, y + h - 32, PAPER, 2))
    candle(x + w - 10, y + h - 10)

def workbench(x, y, w, h):
    wood_top(x, y, w, h, "#5e3a1d")
    add(line(x + 14, y + 14, x + 44, y + 14, WOOD, 4))
    add(rect(x + 40, y + 8, 12, 12, METAL, stroke=METAL_DK, sw=1))
    add(line(x + 62, y + 30, x + 92, y + 22, METAL, 2))
    add(line(x + 62, y + 34, x + 92, y + 30, METAL, 2))
    add(rotated(rect(x + 104, y + 12, 26, 8, STEEL, stroke=METAL_DK, sw=1), 15))
    add(rect(x + 136, y + 28, 18, 12, "#8a7a5a", stroke="#3a3020", sw=1, alpha=0.9))
    for i in range(4):
        add(ellipse(x + 108 + i * 6, y + 34, 4, 4, METAL_DK, stroke="#000000", sw=0))

# --- storage ---------------------------------------------------------------
def bookcase(x, y, w, h, back="w"):
    shadow(x, y, w, h)
    add(rect(x, y, w, h, WOOD_DK, stroke=WOOD_LINE, sw=2))
    add(rect(x + 4, y + 4, w - 8, h - 8, "#1a110a", stroke="#000000", sw=0))
    vertical = h > w
    start, end = (y + 5, y + h - 5) if vertical else (x + 5, x + w - 5)
    depth_max = (w if vertical else h) - 10
    pos, run = start, 0
    while pos < end - 3:
        if run > 64:
            if vertical:
                add(line(x + 3, pos + 1, x + w - 3, pos + 1, WOOD_DK, 3))
            else:
                add(line(pos + 1, y + 3, pos + 1, y + h - 3, WOOD_DK, 3))
            pos += 4
            run = 0
            continue
        t = min(deco.randint(4, 8), int(end - pos))
        if deco.random() < 0.07:
            pos += t
            run += t
            continue
        depth = depth_max * deco.uniform(0.65, 1.0)
        color = deco.choice(BOOK_COLORS)
        if vertical:
            bx = x + 5 if back == "w" else x + w - 5 - depth
            add(rect(bx, pos, depth, t - 1, color, stroke=shade(color, -0.55), sw=1))
        else:
            by = y + 5 if back == "n" else y + h - 5 - depth
            add(rect(pos, by, t - 1, depth, color, stroke=shade(color, -0.55), sw=1))
        pos += t
        run += t

def ladder(x, y, length, horizontal=True):
    if horizontal:
        add(line(x, y + 7, x + length, y + 7, "#000000", 4, 0.35))
        for rx in range(int(x + 8), int(x + length - 2), 12):
            add(line(rx, y + 2, rx, y + 22, WOOD, 3))
        for ry in (y + 2, y + 22):
            add(line(x, ry, x + length, ry, "#8a5a2b", 4))
    else:
        for rx in (x + 2, x + 22):
            add(line(rx, y, rx, y + length, WOOD_DK, 4))
        for ry in range(int(y + 8), int(y + length - 2), 12):
            add(line(x + 2, ry, x + 22, ry, WOOD, 3))

def chest(x, y, w, h):
    shadow(x, y, w, h)
    add(rect(x, y, w, h, "#6b4423", stroke=WOOD_LINE, sw=2))
    grain(x, y, w, h, shade("#6b4423", -0.4), step=8)
    for bx in (x + w * 0.2, x + w * 0.8 - 5):
        add(rect(bx, y, 5, h, METAL, stroke=METAL_DK, sw=1))
    add(rect(x + w / 2 - 5, y + h - 10, 10, 9, "#d4af37", stroke="#7a5c12", sw=1))

def coin_chest(x, y, w, h):
    shadow(x, y, w, h)
    add(rect(x, y, w, h, "#6b4423", stroke=WOOD_LINE, sw=2))
    add(rect(x + 4, y + 4, w - 8, h - 8, "#3a2412", stroke="#000000", sw=0))
    add(rect(x + 7, y + 7, w - 14, h - 14, "#c9a02e", stroke="#000000", sw=0))
    for _ in range(9):
        coin(deco.uniform(x + 10, x + w - 10), deco.uniform(y + 10, y + h - 10))
    for bx in (x + 2, x + w - 6):
        add(rect(bx, y, 4, h, METAL, stroke=METAL_DK, sw=1))

def gold_pile(cx, cy, w, h):
    shadow(cx - w / 2, cy - h / 2, w, h, ell=True, alpha=0.45)
    add(ellipse(cx - w / 2, cy - h / 2, w, h, "#a8841a", stroke="#5a4208", sw=2))
    add(ellipse(cx - w * 0.38, cy - h * 0.36, w * 0.76, h * 0.72, "#d4af37", stroke="#000000", sw=0))
    add(ellipse(cx - w * 0.22, cy - h * 0.22, w * 0.44, h * 0.44, "#f0cf5a", stroke="#000000", sw=0))
    add(ellipse(cx - w * 0.08, cy - h * 0.12, w * 0.16, h * 0.16, "#fff2b0", stroke="#000000", sw=0, alpha=0.9))
    for _ in range(7):
        coin(cx + deco.uniform(-w * 0.6, w * 0.6), cy + deco.uniform(-h * 0.7, h * 0.7))

def strongbox(x, y, w, h):
    shadow(x, y, w, h, alpha=0.45)
    add(rect(x, y, w, h, METAL_DK, stroke="#0c0d0f", sw=2))
    add(outline(x + 5, y + 5, w - 10, h - 10, METAL, 2, 0.9))
    for rx, ry in ((x + 4, y + 4), (x + w - 8, y + 4), (x + 4, y + h - 8), (x + w - 8, y + h - 8)):
        add(ellipse(rx, ry, 4, 4, STEEL, stroke="#000000", sw=0))
    add(ellipse(x + w / 2 - 8, y + h / 2 - 8, 16, 16, METAL, stroke="#0c0d0f", sw=2))
    add(ellipse(x + w / 2 - 2, y + h / 2 - 2, 4, 4, "#d4af37", stroke="#000000", sw=0))
    caption("Strongbox", x - 10, y + h + 4, w + 20)

def gem_casket(x, y, w, h):
    shadow(x, y, w, h, alpha=0.45)
    add(rect(x, y, w, h, "#3a2a1a", stroke=GOLD, sw=2))
    add(rect(x + 6, y + 6, w - 12, h - 12, "#3b1450", stroke="#000000", sw=0))
    gems = ["#e0303a", "#2ec27e", "#3a7bff", "#e8f4ff", "#ffb020", "#c040ff"]
    for i, c in enumerate(gems):
        gx = x + 12 + (i % 3) * ((w - 24) / 2)
        gy = y + 14 + (i // 3) * (h - 28)
        add(rotated(rect(gx - 4, gy - 4, 8, 8, c, stroke=shade(c, -0.5), sw=1), 45))
    caption("Gem casket", x - 10, y + h + 4, w + 20)

def barrel(cx, cy, d=32):
    shadow(cx - d / 2, cy - d / 2, d, d, ell=True, off=3)
    add(ellipse(cx - d / 2, cy - d / 2, d, d, "#6b4423", stroke=METAL_DK, sw=3))
    add(outline(cx - d / 2 + 5, cy - d / 2 + 5, d - 10, d - 10, METAL_DK, 2, 0.9, ell=True))
    for off in (-d * 0.16, d * 0.16):
        add(line(cx + off, cy - d / 2 + 7, cx + off, cy + d / 2 - 7, WOOD_LINE, 1, 0.7))
    add(ellipse(cx - 2, cy - 2, 4, 4, WOOD_LINE, stroke="#000000", sw=0))

def crate(x, y, w, h):
    shadow(x, y, w, h)
    add(rect(x, y, w, h, "#7a5530", stroke=WOOD_LINE, sw=2))
    add(outline(x + 5, y + 5, w - 10, h - 10, "#4a3018", 2, 0.9))
    add(line(x + 5, y + 5, x + w - 5, y + h - 5, "#4a3018", 3))
    add(line(x + w - 5, y + 5, x + 5, y + h - 5, "#4a3018", 3))
    for nx, ny in ((x + 3, y + 3), (x + w - 6, y + 3), (x + 3, y + h - 6), (x + w - 6, y + h - 6)):
        add(ellipse(nx, ny, 3, 3, METAL, stroke="#000000", sw=0))

# --- martial ---------------------------------------------------------------
def rack_frame(x, y, w, h):
    shadow(x, y, w, h)
    add(rect(x, y, w, h, WOOD_DK, stroke=WOOD_LINE, sw=2))
    add(rect(x + 3, y + 3, w - 6, h - 6, "#24170c", stroke="#000000", sw=0))

def weapon_rack(x, y, w, h):
    rack_frame(x, y, w, h)
    kinds = ["sword", "axe", "mace"]
    for i, ry in enumerate(range(int(y + 14), int(y + h - 8), 24)):
        kind = kinds[i % 3]
        if kind == "sword":
            add(line(x + 6, ry, x + 12, ry, WOOD, 3))
            add(line(x + 12, ry - 5, x + 12, ry + 5, GOLD, 2))
            add(line(x + 13, ry, x + w - 5, ry, STEEL, 3))
        elif kind == "axe":
            add(line(x + 6, ry, x + w - 10, ry, WOOD, 3))
            add(polygon([(x + w - 14, ry - 8), (x + w - 5, ry - 6), (x + w - 5, ry + 6),
                         (x + w - 14, ry + 8)], STEEL, stroke=METAL_DK, sw=1))
        else:
            add(line(x + 6, ry, x + w - 12, ry, WOOD, 3))
            add(ellipse(x + w - 15, ry - 5, 10, 10, METAL, stroke=METAL_DK, sw=1))
    caption("Weapons", x - 20, y + h + 4, w + 40)

def spear_rack(x, y, w, h):
    rack_frame(x, y, w, h)
    for ry in range(int(y + 10), int(y + h - 6), 14):
        add(line(x + 4, ry, x + w - 9, ry, WOOD, 2))
        add(polygon([(x + w - 10, ry - 4), (x + w - 3, ry), (x + w - 10, ry + 4)], STEEL,
                    stroke=METAL_DK, sw=1))
    caption("Spears", x - 20, y + h + 4, w + 40)

def shield_rack(x, y, w, h):
    rack_frame(x, y, w, h)
    d = w - 6
    colors = [CLOTH, "#1f3a6b"]
    for i, sy in enumerate(range(int(y + 4), int(y + h - d), int(d + 4))):
        c = colors[i % 2]
        add(ellipse(x + 3, sy, d, d, c, stroke=STEEL, sw=2))
        add(line(x + 3 + d / 2, sy + 3, x + 3 + d / 2, sy + d - 3, GOLD, 1, 0.8))
        add(ellipse(x + 3 + d / 2 - 3, sy + d / 2 - 3, 6, 6, STEEL, stroke=METAL_DK, sw=1))
    caption("Shields", x - 50, y + h + 4, w + 40)

def armor_stand(x, y, w, h):
    rack_frame(x, y, w, h)
    for cy in (y + h * 0.28, y + h * 0.72):
        cx = x + w / 2
        add(ellipse(cx - 14, cy - 14, 28, 28, WOOD, stroke=WOOD_LINE, sw=1, alpha=0.7))
        add(ellipse(cx - 17, cy - 9, 34, 18, METAL, stroke=METAL_DK, sw=2))
        add(line(cx, cy - 8, cx, cy + 8, METAL_DK, 1, 0.8))
        add(ellipse(cx - 7, cy - 7, 14, 14, shade(METAL, 0.3), stroke=METAL_DK, sw=2))
        add(line(cx - 4, cy, cx + 4, cy, "#111111", 2))
    caption("Armor", x - 40, y + h + 4, w + 40)

def anvil(x, y):
    shadow(x - 2, y - 8, 50, 40, ell=True, alpha=0.4)
    add(ellipse(x - 2, y - 8, 50, 40, "#5e3a1d", stroke=WOOD_LINE, sw=2))
    add(outline(x + 6, y - 2, 34, 28, "#3e2713", 1, 0.8, ell=True))
    add(polygon([(x, y + 7), (x + 14, y + 1), (x + 44, y + 1), (x + 44, y + 13), (x + 14, y + 13)],
                METAL, stroke=METAL_DK, sw=2))
    add(line(x + 16, y + 4, x + 42, y + 4, STEEL, 2, 0.8))
    caption("Anvil", x - 22, y + 34, 90)

def forge(x, y, w, h):
    shadow(x, y, w, h, alpha=0.45)
    add(rect(x, y, w, h, "#4a4440", stroke=INK, sw=2))
    for bx in range(int(x + 14), int(x + w), 14):
        add(line(bx, y + 2, bx, y + h - 2, "#2a2624", 1, 0.6))
    add(rect(x + 9, y + 8, w - 18, h - 16, "#1a0f0a", stroke="#000000", sw=0))
    for ex, ey, d, c in ((0.3, 0.45, 14, "#ff4a1a"), (0.55, 0.55, 16, "#ff7a2a"),
                         (0.72, 0.4, 10, "#ffb347"), (0.45, 0.6, 8, "#ffd27f")):
        add(ellipse(x + w * ex - d / 2, y + h * ey - d / 2, d, d, c, stroke="#000000", sw=0, alpha=0.9))
    caption("Forge", x - 10, y + h + 4, w + 20)

def dummy(cx, cy):
    shadow(cx - 15, cy - 11, 30, 22, ell=True)
    add(line(cx - 22, cy, cx + 22, cy, WOOD_DK, 5))
    add(ellipse(cx - 15, cy - 11, 30, 22, STRAW, stroke="#6b5420", sw=2))
    add(outline(cx - 8, cy - 6, 16, 12, "#a83030", 2, 0.9, ell=True))
    add(ellipse(cx - 6, cy - 22, 12, 12, "#c9a65a", stroke="#6b5420", sw=1))
    caption("Dummy", cx - 40, cy + 16, 80)

def banner(x, y, w, h):
    add(polygon([(x + 3, y + 3), (x + w + 3, y + 3), (x + w + 3, y + h + 3),
                 (x + w / 2 + 3, y + h - 12 + 3), (x + 3, y + h + 3)], "#000000", alpha=0.35))
    add(polygon([(x, y), (x + w, y), (x + w, y + h), (x + w / 2, y + h - 12), (x, y + h), (x, y)],
                CLOTH, stroke="#3a0d0d", sw=2))
    add(polygon([(x + 4, y + 4), (x + w - 4, y + 4), (x + w - 4, y + h - 8),
                 (x + w / 2, y + h - 18), (x + 4, y + h - 8), (x + 4, y + 4)],
                "#000000", alpha=0, stroke=GOLD, sw=1))
    cx, cy = x + w / 2, y + h * 0.4
    add(polygon([(cx, cy - 10), (cx + 8, cy), (cx, cy + 10), (cx - 8, cy)], GOLD,
                stroke="#7a5c12", sw=1))

# --- decor -----------------------------------------------------------------
def rug(x, y, w, h, fill=CLOTH, ell=False):
    dark = shade(fill, -0.35)
    if ell:
        add(ellipse(x, y, w, h, fill, stroke="#2a0a0a", sw=2, alpha=0.95))
        add(outline(x + 8, y + 8, w - 16, h - 16, GOLD, 2, 0.85, ell=True))
        add(outline(x + 15, y + 15, w - 30, h - 30, dark, 4, 0.9, ell=True))
        add(outline(x + 26, y + 26, w - 52, h - 52, GOLD, 1, 0.6, ell=True))
        mw, mh = w * 0.42, h * 0.42
        add(ellipse(x + (w - mw) / 2, y + (h - mh) / 2, mw, mh, dark, stroke=GOLD, sw=1, alpha=0.8))
        return
    add(rect(x, y, w, h, fill, stroke="#2a0a0a", sw=2, alpha=0.95))
    add(outline(x + 5, y + 5, w - 10, h - 10, GOLD, 2, 0.85))
    add(outline(x + 10, y + 10, w - 20, h - 20, dark, 3, 0.9))
    long_x = w >= h
    short = min(w, h)
    n = max(1, round(max(w, h) / (short * 1.8)))
    for i in range(n):
        if long_x:
            cx, cy = x + w * (i + 0.5) / n, y + h / 2
        else:
            cx, cy = x + w / 2, y + h * (i + 0.5) / n
        rx, ry = short * 0.32, short * 0.28
        add(polygon([(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)],
                    dark, stroke=GOLD, sw=1))
        add(polygon([(cx, cy - ry * 0.45), (cx + rx * 0.45, cy), (cx, cy + ry * 0.45),
                     (cx - rx * 0.45, cy)], GOLD, alpha=0.6))
    fringe = "#d8c48a"
    if long_x:
        for fy in range(int(y + 4), int(y + h - 2), 6):
            add(line(x - 5, fy, x, fy, fringe, 1, 0.8))
            add(line(x + w, fy, x + w + 5, fy, fringe, 1, 0.8))
    else:
        for fx in range(int(x + 4), int(x + w - 2), 6):
            add(line(fx, y - 5, fx, y, fringe, 1, 0.8))
            add(line(fx, y + h, fx, y + h + 5, fringe, 1, 0.8))

def pedestal(cx, cy):
    shadow(cx - 35, cy - 35, 70, 70, ell=True, alpha=0.45)
    add(ellipse(cx - 35, cy - 35, 70, 70, "#5e574e", stroke=INK, sw=2))
    add(ellipse(cx - 28, cy - 28, 56, 56, "#7d766b", stroke="#3a3630", sw=1))
    add(ellipse(cx - 21, cy - 21, 42, 42, "#9a9286", stroke="#3a3630", sw=1))
    add(rect(cx - 16, cy - 11, 15, 22, "#4b2366", stroke=GOLD, sw=1))
    add(rect(cx + 1, cy - 11, 15, 22, "#4b2366", stroke=GOLD, sw=1))
    add(rect(cx - 14, cy - 9, 12, 18, PAPER, stroke="#000000", sw=0))
    add(rect(cx + 2, cy - 9, 12, 18, PAPER, stroke="#000000", sw=0))
    for ly in range(int(cy - 6), int(cy + 8), 3):
        add(line(cx - 12, ly, cx - 4, ly, "#6b5a7a", 1, 0.7))
        add(line(cx + 4, ly, cx + 12, ly, "#6b5a7a", 1, 0.7))
    add(outline(cx - 42, cy - 42, 84, 84, "#b28cff", 3, 0.45, ell=True))

def hearth(x, y, w, h):
    shadow(x, y, w, h, alpha=0.45)
    add(rect(x, y, w, h, "#5a524a", stroke=INK, sw=2))
    for bx in range(int(x + 15), int(x + w), 15):
        add(line(bx, y + 2, bx, y + 7, "#2a2624", 1, 0.7))
    add(rect(x + 12, y + 7, w - 24, h - 10, "#1a0f0a", stroke="#000000", sw=0))
    add(line(x + w * 0.3, y + h - 6, x + w * 0.7, y + 10, "#4a2a14", 4))
    add(line(x + w * 0.3, y + 10, x + w * 0.7, y + h - 6, "#4a2a14", 4))
    for ex, d, c in ((0.5, 18, "#ff7a2a"), (0.38, 12, "#ff4a1a"), (0.62, 12, "#ff4a1a"), (0.5, 9, "#ffd27f")):
        add(ellipse(x + w * ex - d / 2, y + h / 2 - d / 2 + 2, d, d, c, stroke="#000000", sw=0, alpha=0.9))
    caption("Hearth", x + w / 2 - 45, y + h + 4)

def chandelier(cx, cy, r=18):
    add(outline(cx - r, cy - r, 2 * r, 2 * r, GOLD, 2, 0.7, ell=True))
    add(line(cx - r, cy, cx + r, cy, GOLD, 1, 0.5))
    add(line(cx, cy - r, cx, cy + r, GOLD, 1, 0.5))
    add(ellipse(cx - 4, cy - 4, 8, 8, "#d4af37", stroke="#7a5c12", sw=1))
    for i in range(6):
        a = math.tau * i / 6
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        add(ellipse(px - 3, py - 3, 6, 6, "#ffe2a0", stroke="#7a5c12", sw=1))

def statue(cx, cy):
    shadow(cx - 22, cy - 22, 44, 44, alpha=0.45)
    add(rect(cx - 22, cy - 22, 44, 44, "#6e665d", stroke=INK, sw=2))
    add(outline(cx - 18, cy - 18, 36, 36, "#8c8478", 1, 0.8))
    add(ellipse(cx - 13, cy - 9, 26, 22, "#a39b8f", stroke="#4a443d", sw=1))
    add(ellipse(cx - 6, cy - 14, 12, 12, "#bdb5a8", stroke="#4a443d", sw=1))

def coat_stand(cx, cy):
    shadow(cx - 14, cy - 14, 28, 28, ell=True, off=3)
    add(ellipse(cx - 14, cy - 14, 28, 28, WOOD_DK, stroke=WOOD_LINE, sw=2))
    for i in range(4):
        a = math.tau * i / 4 + math.pi / 4
        add(line(cx, cy, cx + 12 * math.cos(a), cy + 12 * math.sin(a), WOOD, 3))
    add(ellipse(cx - 4, cy - 4, 8, 8, WOOD, stroke=WOOD_LINE, sw=1))
    add(ellipse(cx + 2, cy - 11, 12, 16, "#3a4a2e", stroke="#1a2414", sw=1, alpha=0.9))

def wall_sconce(cx, cy, facing="e", color="#ffb347"):
    dx, dy = {"e": (1, 0), "w": (-1, 0), "s": (0, 1), "n": (0, -1)}[facing]
    add(ellipse(cx - 8, cy - 8, 16, 16, "#3a3630", stroke=METAL_DK, sw=2))
    bx, by = cx + dx * 14, cy + dy * 14
    add(line(cx, cy, bx, by, METAL_DK, 4))
    add(ellipse(bx - 8, by - 6, 16, 10, "#c9a24a", stroke="#7a5c12", sw=1))
    add(ellipse(bx - 3, by - 9, 6, 10, color, stroke="#000000", sw=0, alpha=0.9))

def tapestry(x, y, w, h, fill="#6e1c1c", trim=GOLD):
    add(rect(x - 5, y - 5, w + 10, 8, WOOD_DK, stroke=WOOD_LINE, sw=1))
    add(line(x - 5, y + 1, x + w + 5, y + 1, GOLD, 1, 0.8))
    add(polygon([(x, y + 3), (x + w, y + 3), (x + w, y + h),
                 (x + w / 2, y + h - 12), (x, y + h)], fill, stroke="#2a0a0a", sw=2))
    add(polygon([(x + 5, y + 9), (x + w - 5, y + 9), (x + w - 5, y + h - 7),
                 (x + w / 2, y + h - 18), (x + 5, y + h - 7)],
                "#000000", alpha=0, stroke=trim, sw=1))
    cx, cy = x + w / 2, y + h * 0.4
    add(polygon([(cx, cy - 9), (cx + 7, cy), (cx, cy + 9), (cx - 7, cy)],
                trim, stroke="#7a5c12", sw=1))
    for fx in range(int(x + 4), int(x + w), 8):
        add(line(fx, y + h - 4, fx, y + h + 4, trim, 1, 0.7))

def relief(x, y, w, h, motif="sun", color=GOLD):
    shadow(x, y, w, h, alpha=0.3)
    add(rect(x, y, w, h, "#5e574e", stroke=INK, sw=2))
    add(outline(x + 4, y + 4, w - 8, h - 8, "#8c8478", 1, 0.8))
    cx, cy = x + w / 2, y + h / 2
    r = min(w, h) * 0.28
    if motif == "sun":
        add(ellipse(cx - r, cy - r, 2 * r, 2 * r, color, stroke="#7a5c12", sw=1))
        for i in range(8):
            a = math.tau * i / 8
            add(line(cx + r * 1.2 * math.cos(a), cy + r * 1.2 * math.sin(a),
                     cx + r * 1.7 * math.cos(a), cy + r * 1.7 * math.sin(a), color, 2, 0.8))
    elif motif == "shield":
        add(polygon([(cx, cy - r), (cx + r, cy - r * 0.4), (cx + r * 0.8, cy + r),
                     (cx, cy + r * 1.25), (cx - r * 0.8, cy + r), (cx - r, cy - r * 0.4)],
                    color, stroke="#7a5c12", sw=1))
    elif motif == "sword":
        add(line(cx, cy + r, cx, cy - r, METAL, 4))
        add(line(cx - r * 0.8, cy - r * 0.6, cx + r * 0.8, cy - r * 0.6, GOLD, 3))
        add(ellipse(cx - 2, cy + r - 2, 4, 4, GOLD, stroke="#7a5c12", sw=1))
    elif motif == "skull":
        add(ellipse(cx - r, cy - r * 0.9, 2 * r, 1.8 * r, "#d8d0bd", stroke="#7a7365", sw=1))
        add(ellipse(cx - r * 0.5, cy - r * 0.3, r * 0.35, r * 0.3, "#2a2622", stroke="#000000", sw=0))
        add(ellipse(cx + r * 0.15, cy - r * 0.3, r * 0.35, r * 0.3, "#2a2622", stroke="#000000", sw=0))
        add(line(cx - r * 0.3, cy + r * 0.3, cx + r * 0.3, cy + r * 0.6, "#7a7365", 1, 0.8))
    elif motif == "coin":
        for i in range(3):
            add(ellipse(cx - r + i * r * 0.5, cy - r * 0.6 + i * r * 0.3,
                        2 * r, 2 * r, color, stroke="#7a5c12", sw=1))
    elif motif == "flame":
        add(polygon([(cx, cy - r), (cx + r * 0.7, cy + r * 0.2),
                     (cx, cy + r), (cx - r * 0.7, cy + r * 0.2)],
                    "#ff7a2a", stroke="#7a2e00", sw=1))
        add(polygon([(cx, cy - r * 0.3), (cx + r * 0.3, cy + r * 0.4),
                     (cx, cy + r * 0.8), (cx - r * 0.3, cy + r * 0.4)],
                    "#ffd27f", stroke="#000000", sw=0))
    elif motif == "book":
        add(rect(cx - r, cy - r * 0.8, r, r * 1.6, "#2e4a6b", stroke=shade("#2e4a6b", -0.5), sw=1))
        add(rect(cx, cy - r * 0.8, r, r * 1.6, "#7a2e22", stroke=shade("#7a2e22", -0.5), sw=1))
        add(line(cx, cy - r * 0.8, cx, cy + r * 0.8, GOLD, 1, 0.8))
    else:
        add(ellipse(cx - r, cy - r, 2 * r, 2 * r, color, stroke="#7a5c12", sw=1))

def framed_panel(x, y, w, h, title="", lines=()):
    shadow(x, y, w, h, alpha=0.3)
    add(rect(x, y, w, h, WOOD_DK, stroke=GOLD, sw=2))
    add(rect(x + 4, y + 4, w - 8, h - 8, PAPER, stroke="#9a8f78", sw=1))
    text = title if not lines else title + "\n" + "\n".join(lines)
    add(label(text, x + 7, y + 7, w - 14, h - 14, fs=9, tc="#3a2a1a"))

def torch(cx, cy, dim=20, bright=10):
    add(rect(cx - 6, cy - 6, 12, 12, "#2a2624", stroke=INK, sw=1))
    add(ellipse(cx - 6, cy - 6, 12, 12, "#ff7a2a", stroke="#6a2e00", sw=1))
    add(ellipse(cx - 3, cy - 3, 6, 6, "#ffd27f", stroke="#000000", sw=0))
    lights.append(light(cx, cy, dim, bright, "#ff9b40"))

def rune_seal(cx, cy, glyph, name, color, order):
    seal = ellipse(cx - 28, cy - 28, 56, 56, "#1a1714", stroke=color, sw=3, alpha=0.85)
    seal["flags"][SCOPE] = {
        "puzzle": PUZZLE_ID, "rune": name, "order": order, "glyph": glyph
    }
    mark = label(glyph, cx - 22, cy - 20, 44, 40, fs=26, tc=color)
    mark["flags"][SCOPE] = {
        "puzzle": PUZZLE_ID, "rune": name, "order": order
    }
    drawings.extend([seal, mark])
    lights.append(light(cx, cy, 12, 4, color, anim="pulse", speed=2, intensity=2, alpha=0.35))

def sarcophagus(x, y, w, h, name=""):
    shadow(x, y, w, h, alpha=0.45)
    add(rect(x, y, w, h, "#6e6a63", stroke="#2a2825", sw=2))
    add(outline(x + 5, y + 5, w - 10, h - 10, "#8c8478", 1, 0.8))
    add(rect(x + 8, y + 8, w - 16, h - 16, "#7d766b", stroke="#3a3630", sw=1))
    cx = x + w / 2
    add(ellipse(cx - 8, y + 18, 16, 14, "#a39b8f", stroke="#4a443d", sw=1))
    add(polygon([(cx - 10, y + 34), (cx + 10, y + 34),
                 (cx + 6, y + h - 20), (cx - 6, y + h - 20)],
                "#5e584f", stroke="#3a3630", sw=1))
    add(line(cx - 9, y + 46, cx + 9, y + 46, "#b3aa9c", 2, 0.8))
    add(line(cx, y + 36, cx, y + 56, "#b3aa9c", 2, 0.8))
    add(line(x + 12, y + h - 34, x + 26, y + h - 20, "#3a3630", 1, 0.7))
    if name:
        caption(name, x - 10, y + h + 4, w + 20)

def bone_pile(cx, cy, d=26):
    shadow(cx - d / 2, cy - d / 2, d, d, ell=True, alpha=0.35)
    for i in range(4):
        add(rotated(rect(cx - 12 + i * 4, cy - 4 + deco.randint(-4, 4), 18, 4,
                         "#d8d0bd", stroke="#7a7365", sw=1), deco.randint(-35, 35)))
    add(ellipse(cx - 6, cy - 9, 12, 10, "#e2dac6", stroke="#7a7365", sw=1))
    add(ellipse(cx - 3, cy - 6, 2, 2, "#2a2622", stroke="#000000", sw=0))
    add(ellipse(cx + 2, cy - 6, 2, 2, "#2a2622", stroke="#000000", sw=0))
    add(line(cx - 2, cy - 1, cx + 1, cy + 2, "#7a7365", 1, 0.8))

def skull_niche(x, y, w=34, h=50):
    add(rect(x, y, w, h, "#1a1817", stroke="#4a443d", sw=2))
    add(ellipse(x + 9, y + 8, 16, 14, "#d8d0bd", stroke="#7a7365", sw=1))
    add(ellipse(x + 12, y + 11, 2, 2, "#2a2622", stroke="#000000", sw=0))
    add(ellipse(x + 17, y + 11, 2, 2, "#2a2622", stroke="#000000", sw=0))
    add(line(x + 11, y + 16, x + 14, y + 19, "#7a7365", 1, 0.8))
    add(ellipse(x + 11, y + 30, 6, 9, "#f2e6c8", stroke="#000000", sw=0))
    add(ellipse(x + 13, y + 28, 2, 3, "#8fa9ff", stroke="#000000", sw=0, alpha=0.85))

def cobweb(x, y, r=26):
    for i in range(4):
        a = math.tau * i / 4
        add(line(x, y, x + r * math.cos(a), y + r * math.sin(a), "#cfc9bb", 1, 0.35))
    for rr in (r * 0.4, r * 0.7):
        pts = []
        for i in range(5):
            a = math.tau * i / 4
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        add(polygon(pts, "#000000", alpha=0, stroke="#cfc9bb", sw=1))

# --- Crypt ---
plaque("Crypt", 966, 214, 120)
sarcophagus(1000, 260, 70, 130, "Lord")
sarcophagus(1175, 260, 70, 130, "Lady")
sarcophagus(1350, 260, 70, 130, "Heir")
bone_pile(1095, 410)
bone_pile(1310, 405)
skull_niche(970, 260)
skull_niche(1400, 260)
cobweb(965, 210, 30)
cobweb(1440, 210, 30)
cobweb(965, 440, 30)
cobweb(1440, 440, 30)
lights.append(light(1200, 330, 14, 4, "#8fa9ff", anim="pulse", speed=2, intensity=2, alpha=0.3))
lights.append(light(1350, 300, 10, 3, "#8fa9ff", anim="pulse", speed=3, intensity=2, alpha=0.25))
relief(1100, 212, 80, 48, "skull", color="#b8b0a2")
wall_sconce(960, 360, facing="e", color="#8fa9ff")
wall_sconce(1440, 360, facing="w", color="#8fa9ff")

# --- Library ---
rug(250, 540, 220, 220, ell=True)
rug(370, 830, 150, 80, fill="#2e3f5a")
bookcase(10, 495, 44, 260, back="w")
bookcase(546, 440, 44, 160, back="e")
bookcase(546, 820, 44, 160, back="e")
bookcase(260, 406, 280, 34, back="n")
table(90, 500, 140, 70, settings=(), candles=[(160, 535)])
book(102, 510, 26, 18, "#2e4a6b", rot=-12)
book(196, 540, 24, 18, "#5a1f1f", rot=8)
paper(130, 545, 18, 14, rot=20)
chair(120, 482, "s"); chair(200, 482, "s"); chair(120, 588, "n"); chair(200, 588, "n")
desk(420, 465, 110, 60)
chair(465, 540, "n")
ladder(65, 760, 100)
pedestal(360, 650)
caption("Spellbook pedestal", 275, 764, 170)
add(outline(325, 615, 70, 70, "#ff4040", 3, hidden=True))
add(label("⚠ TRAP: spellbook\n(DC15 Perc/Disarm, 2d6 poison)", 270, 590, 220, 40,
          fs=13, tc="#ff8080", hidden=True))
lights.append(light(160, 535, 10, 5, "#ffcf7a", anim="flame", speed=2, intensity=2))
lights.append(light(520, 515, 10, 5, "#ffcf7a", anim="flame", speed=2, intensity=2))
lights.append(light(360, 650, 15, 5, "#9a6bff", anim="pulse", speed=2, intensity=3, alpha=0.4))
torch(15, 480)
torch(15, 940)
tapestry(70, 410, 110, 80, fill="#3a2e5a")
framed_panel(500, 610, 70, 50, "Catalog", ("Shelf A-F", "Restricted"))
wall_sconce(588, 620, facing="w")
wall_sconce(588, 880, facing="w")

# --- Vault ---
icx1, icy1, icx2, icy2 = 120, 1250, 420, 1350
coin_chest(icx1 + 30, icy1 + 20, 70, 36)
coin_chest(icx2 - 100, icy1 + 20, 70, 36)
gold_pile((icx1 + icx2) / 2, icy1 + 40, 90, 40)
strongbox(40, 1450, 70, 50)
gem_casket(480, 1450, 70, 50)
lights.append(light((icx1 + icx2) / 2, icy1 + 60, 10, 5, "#ffd76a",
                    anim="pulse", speed=2, intensity=2, alpha=0.4))
torch(40, 1040)
torch(560, 1040)
relief(10, 1120, 50, 70, "coin")
tapestry(380, 1005, 110, 70, fill="#3a2e22")
framed_panel(20, 1520, 100, 50, "Ledger", ("Deposits", "Sealed"))
wall_sconce(10, 1300, facing="e")
wall_sconce(590, 1300, facing="w")

# Vault puzzle: Seals of the Three Lights
rune_seal(70, 1080, "☀", "sun", "#ffd76a", 1)
rune_seal(300, 1080, "☾", "moon", "#c8d2e0", 2)
rune_seal(530, 1080, "✦", "star", "#9ad7ff", 3)

clue = plaque("Seals of Three Lights\nDawn (Sun) - Dusk (Moon) - Guide (Star)", 40, 1160, 340, 60)
clue["flags"][SCOPE] = {"puzzle": PUZZLE_ID, "clue": True}
drawings.append(clue)
drawings.append(label("The inner door wakes only to the ordered lights.",
                      40, 1224, 340, 20, fs=12, tc="#ffd27f"))

gm = label(
    "GM: Seals order Sun → Moon → Star. Correct order unlocks the inner vault door (300,1800)-(400,1800). Wrong order: alarm; seals reset.",
    40, 1370, 360, 40, fs=12, tc="#ff9a9a", hidden=True
)
gm["flags"][SCOPE] = {"puzzle": PUZZLE_ID, "solution": SOLUTION, "gmOnly": True}
drawings.append(gm)

# --- Guard Hall ---
rug(1950, 650, 160, 120, fill="#3a3020")
bench(1830, 460, 100, 26)
chest(2030, 465, 70, 40)
table(1970, 680, 120, 60)
mug(1990, 696); mug(2052, 722); mug(2070, 694)
for px, py, rot in ((2010, 700, 12), (2024, 712, -18), (2036, 698, 30)):
    add(rotated(rect(px, py, 10, 14, PAPER, stroke="#5a5040", sw=1), rot))
candle(2030, 726)
chair(1990, 662, "s"); chair(2050, 662, "s"); chair(1990, 758, "n"); chair(2050, 758, "n")
spear_rack(1815, 500, 30, 140)
shield_rack(2355, 580, 30, 180)
banner(2140, 404, 40, 60)
for cx in (1920, 2060):
    for cy in (520, 820):
        pillar(*MAP(cx, cy), r=18)
torch(1815, 440)
torch(2385, 440)
torch(2130, 960)
tapestry(2200, 420, 120, 80, fill="#2e3f5a")
relief(1810, 840, 40, 70, "sword")
framed_panel(2270, 860, 90, 55, "Roster", ("Watch A", "Watch B"))
wall_sconce(1815, 900, facing="e")
wall_sconce(2385, 900, facing="w")

# --- Armory ---
weapon_rack(1810, 1200, 40, 260)
armor_stand(2346, 1060, 44, 80)
armor_stand(2346, 1360, 44, 80)
workbench(1900, 1120, 170, 50)
stool(1935, 1192); stool(2015, 1192)
anvil(2084, 1110)
forge(2170, 1015, 80, 48)
crate(1900, 1280, 70, 60)
crate(1910, 1350, 50, 44)
barrel(2016, 1292); barrel(2052, 1292); barrel(2034, 1322)
dummy(2107, 1287)
lights.append(light(2210, 1039, 18, 6, "#ff7a2a", anim="torch", speed=4, intensity=4))
torch(1815, 1030)
torch(2385, 1550)
relief(2350, 1200, 40, 70, "flame")
framed_panel(1810, 1480, 85, 50, "Tools", ("Anvil", "Forge"))
wall_sconce(1815, 1140, facing="e")
wall_sconce(2385, 1310, facing="w")

# --- Great Hall ---
rug(900, 850, 600, 60)
table(1000, 670, 130, 50, settings=[(1025, 707), (1085, 707)], goblets=[(1040, 698), (1100, 698)],
      candles=[(1065, 684)])
chair(1025, 732, "n"); chair(1085, 732, "n"); chair(986, 695, "e"); chair(1144, 695, "w")
table(1000, 1000, 130, 50, settings=[(1025, 1013), (1085, 1013)], goblets=[(1040, 1022), (1100, 1022)],
      candles=[(1065, 1036)])
chair(1025, 988, "s"); chair(1085, 988, "s"); chair(986, 1025, "e"); chair(1144, 1025, "w")
table(1450, 850, 60, 130, settings=[(1464, 880), (1464, 950)], goblets=[(1478, 868), (1478, 938)],
      candles=[(1492, 915)], fill="#5e3a1d")
chair(1436, 880, "e"); chair(1436, 950, "e")
throne(1530, 890, 45, 70)
hearth(1430, 606, 120, 36)
bookcase(810, 900, 30, 100, back="w")
shadow(1300, 1120, 260, 30, alpha=0.4)
add(rect(1300, 1120, 260, 30, "#6e665d", stroke=INK, sw=2))
add(outline(1306, 1124, 248, 22, "#8c8478", 2, 0.8))
add(line(1304, 1121, 1556, 1121, GOLD, 2, 0.7))
for cx in (1100, 1400):
    chandelier(cx, 900)
    lights.append(light(cx, 900, 25, 10, "#ffc070", anim="flame", speed=2, intensity=2))
lights.append(light(1490, 625, 30, 15, "#ff8a3a", anim="torch", speed=3, intensity=4))
torch(820, 620)
tapestry(900, 610, 110, 90, fill="#6e1c1c")
tapestry(1200, 610, 110, 90, fill="#1f3a6b")
relief(1560, 640, 30, 60, "shield")
framed_panel(830, 1080, 90, 55, "Orders", ("West watch", "East watch"))
wall_sconce(815, 850, facing="e")
wall_sconce(1590, 930, facing="w")

# --- Entrance Hall ---
rug(1100, 1600, 200, 60)
bench(1012, 1610, 26, 90)
bench(1362, 1610, 26, 90)
coat_stand(1330, 1575)
statue(1100, 1745)
statue(1300, 1745)
torch(1020, 1560)
torch(1380, 1560)
tapestry(1020, 1510, 70, 80, fill="#3a4a2e")
tapestry(1310, 1510, 70, 80, fill="#6e1c1c")
relief(1180, 1520, 60, 60, "shield")
wall_sconce(1005, 1570, facing="e")
wall_sconce(1395, 1570, facing="w")

drawings += [
    plaque("Library", 16, 414, 150),
    plaque("Vault", 16, 1014, 130),
    plaque("Guard Hall", 1816, 414, 190),
    plaque("Armory", 1816, 1014, 150),
    plaque("Great Hall", 816, 614, 200),
    plaque("Entrance Hall", 1016, 1514, 220),
    label("Inner vault door", 200, 1360, 120, 22, fs=13, tc="#ffd27f", hidden=True),
]

def remap_drawing(d):
    s = d["shape"]
    (ox, oy), (nx, ny) = _room_at(d["x"] + s["width"] / 2, d["y"] + s["height"] / 2, margin=40)
    d["x"] = _num(nx + (d["x"] - ox) * SCALE)
    d["y"] = _num(ny + (d["y"] - oy) * SCALE)
    s["width"] = _num(s["width"] * SCALE)
    s["height"] = _num(s["height"] * SCALE)
    s["points"] = [_num(p * SCALE) for p in s["points"]]
    d["fontSize"] = int(round(d["fontSize"] * SCALE))

def remap_light(l):
    (ox, oy), (nx, ny) = _room_at(l["x"], l["y"])
    l["x"] = _num(nx + (l["x"] - ox) * SCALE)
    l["y"] = _num(ny + (l["y"] - oy) * SCALE)
    l["config"]["bright"] = _num(l["config"]["bright"] * SCALE)
    l["config"]["dim"] = _num(l["config"]["dim"] * SCALE)

for d in drawings[room_decor_start:]:
    remap_drawing(d)
for l in lights[room_light_start:]:
    remap_light(l)

# Floors whose rooms are already in final coordinates, drawn above the room floors
drawings[FLOOR_FILL_AT:FLOOR_FILL_AT] = [
    rect(1300, 100, 800, 400, "#2b2a31", stroke="#000000", sw=0),
    rect(1400, 1900, 600, 500, "#423a31", stroke="#000000", sw=0),
    rect(2500, 0, 900, 400, "#2e2e33", stroke="#000000", sw=0),
    rect(3400, 0, 1200, 400, "#2a1d33", stroke="#000000", sw=0),
    rect(IV_X1, IV_Y1, IV_X2 - IV_X1, IV_Y2 - IV_Y1, "#1d1a24", stroke="#000000", sw=0),
]

# --- Corridors (new coordinates, each one square wide on grid lines) ---
for x, y, w, h in [(900, 800, 200, 100), (900, 1400, 200, 100),
                   (2300, 1000, 200, 100), (2300, 1400, 200, 100),
                   (1600, 1600, 100, 300), (2100, 100, 400, 100)]:
    cx, cy = x + w / 2, y + h / 2
    lights.append(light(cx, cy, 12, 5, "#ffb86b", anim="torch", speed=3, intensity=2))
rug(1615, 1630, 70, 240, fill="#5a2a1a")
wall_sconce(1000, 505, facing="s", color="#b26bff")
wall_sconce(2400, 505, facing="s", color="#b26bff")

# --- Magic Room (final coordinates) ---
def lectern(cx, cy):
    shadow(cx - 22, cy - 12, 44, 24, alpha=0.4)
    add(rect(cx - 22, cy - 12, 44, 24, WOOD_DK, stroke=WOOD_LINE, sw=2))
    add(rect(cx - 19, cy - 9, 18, 18, PAPER, stroke="#9a8f78", sw=1))
    add(rect(cx + 1, cy - 9, 18, 18, PAPER, stroke="#9a8f78", sw=1))
    add(line(cx, cy - 9, cx, cy + 9, "#6b5a7a", 2))
    for ly in range(int(cy - 5), int(cy + 8), 4):
        add(line(cx - 15, ly, cx - 4, ly, "#6b5a7a", 1, 0.7))
        add(line(cx + 4, ly, cx + 15, ly, "#6b5a7a", 1, 0.7))
    caption("Spellbook lectern", cx - 70, cy + 16, 140)

mcx, mcy = 4000, 200
for r, sw, a in ((120, 3, 0.7), (92, 2, 0.6), (60, 2, 0.5)):
    add(outline(mcx - r, mcy - r, 2 * r, 2 * r, "#b26bff", sw, a, ell=True))
MAGIC_GLYPHS = ["✦", "☾", "☀", "✧", "✶", "☽", "✹", "☆"]
for i, glyph in enumerate(MAGIC_GLYPHS):
    a = math.tau * i / len(MAGIC_GLYPHS)
    gx, gy = mcx + 106 * math.cos(a), mcy + 106 * math.sin(a)
    add(label(glyph, gx - 12, gy - 12, 24, 24, fs=16, tc="#d9b8ff"))
for gx, gy, glyph in ((3480, 80, "✧"), (3500, 200, "☾"), (4420, 80, "☀"), (4420, 205, "✶")):
    add(label(glyph, gx, gy, 24, 24, fs=14, tc="#9ad7ff"))
lights.append(light(mcx, mcy, 120, 40, "#b26bff", anim="pulse", speed=2, intensity=2, alpha=0.35))
lectern(mcx, mcy)
plaque("Magic Room", 3940, 336, 150)
torch(3430, 40)
torch(4570, 370)

# --- Antichamber (final coordinates) ---
def wizard_statue(cx, cy):
    statue(cx, cy)
    add(polygon([(cx - 13, cy - 12), (cx + 13, cy - 12), (cx + 3, cy - 36)],
                "#3b2a6b", stroke="#1a1030", sw=1))
    add(line(cx + 14, cy - 20, cx + 14, cy + 16, WOOD_DK, 3))
    add(ellipse(cx + 11, cy - 26, 6, 6, "#9ad7ff", stroke="#000000", sw=0))

for cx, cy in ((2545, 45), (3355, 45), (2545, 355), (3355, 355)):
    wizard_statue(cx, cy)
plaque("Antichamber", 2875, 24, 150)
torch(2950, 382)
lights.append(light(2950, 200, 40, 15, "#c8b0ff", anim="pulse", speed=2, intensity=2, alpha=0.3))

# Structure on top
for cx, cy, r in pillars:
    d = 2 * r + 6
    drawings.append(ellipse(cx - d / 2 + 4, cy - d / 2 + 4, d, d, "#000000", stroke="#000000", sw=0, alpha=0.4))
    drawings.append(ellipse(cx - d / 2, cy - d / 2, d, d, STONE_HI, stroke=INK, sw=3))
    drawings.append(outline(cx - d / 2 + 5, cy - d / 2 + 5, d - 10, d - 10, "#8c8478", 1, 0.8, ell=True))

all_wall_lines = exterior + inner_wall_lines
for x1, y1, x2, y2 in all_wall_lines:
    drawings.append(line(x1, y1, x2, y2, INK, 14))
for x1, y1, x2, y2 in all_wall_lines:
    drawings.append(line(x1, y1, x2, y2, STONE, 8))
for x1, y1, x2, y2 in exterior:
    drawings.append(line(x1, y1, x2, y2, STONE_HI, 4, alpha=0.8))

for x1, y1, x2, y2, flags, kind in door_lines:
    if x1 == x2:
        x, y, w, h = x1 - 6, y1 + 2, 12, max(4, y2 - y1 - 4)
    else:
        x, y, w, h = x1 + 2, y1 - 6, max(4, x2 - x1 - 4), 12
    if kind == 2:
        drawings.append(outline(x - 4, y - 4, w + 8, h + 8, "#b26bff", 3, hidden=True))
        continue
    drawings.append(rect(x, y, w, h, "#8a5a2b", stroke=WOOD_LINE, sw=2))
    if flags and flags.get(SCOPE, {}).get("trapped"):
        drawings.append(outline(x - 4, y - 4, w + 8, h + 8, "#ff4040", 3, hidden=True))
    if flags and flags.get(SCOPE, {}).get("puzzle"):
        drawings.append(outline(x - 4, y - 4, w + 8, h + 8, "#7fd4ff", 3, hidden=True))

drawings += [
    label("West corridor", 910, 810, 180, 20, fs=12, tc="#cbbfa6"),
    label("East corridor", 2310, 1010, 180, 20, fs=12, tc="#cbbfa6"),
    label("Crypt passage", 2140, 140, 180, 20, fs=12, tc="#cbbfa6"),
]

drawings += [
    label("⚠ TRAP: poison needle\n(DC15 Perc/Disarm, 2d6 poison)", 912, 1340, 260, 40,
          fs=14, tc="#ff8080", hidden=True),
    label("Trapped vault exit door", 912, 1510, 180, 22, fs=13, tc="#ffaaaa", hidden=True),
    label("⚠ TRAP: poison needle\n(DC15 Perc/Disarm, 2d6 poison)", 1420, 1915, 220, 40,
          fs=13, tc="#ff8080", hidden=True),
]

for note in ROOM_NOTES:
    note["x"], note["y"] = MAP(note["x"], note["y"])
    note["w"] = _num(note["w"] * SCALE)
    note["h"] = _num(note["h"] * SCALE)
    drawings.append(gm_note(note))
for note in NEW_ROOM_NOTES:
    drawings.append(gm_note(note))

drawings.append(label(
    "SECRET: Library ↔ Guard Hall passage (900,500)-(2500,600).\n"
    "Secret doors: west (900,500)-(900,600), east (2500,500)-(2500,600).\n"
    "Crypt door: north at (1600,500)-(1700,500).\n"
    "DC 15 Perception to spot from either room.",
    950, 610, 1100, 75, fs=12, tc="#d9a6ff", hidden=True
))

for i, d in enumerate(drawings):
    d["sort"] = i
    d["z"] = i

scene = {
    "name": "Castle Mournwatch",
    "active": False, "navigation": True, "navOrder": 0, "navName": "",
    "background": {"src": None, "scaleX": 1, "scaleY": 1, "offsetX": 0, "offsetY": 0, "rotation": 0, "tint": None},
    "foregroundElevation": 20, "foreground": None, "thumb": None,
    "width": 4700, "height": 2500, "padding": 0,
    "initial": {"x": 1700, "y": 1250, "scale": 0.3},
    "backgroundColor": "#121110",
    "grid": {"type": 1, "size": 100, "color": "#000000", "alpha": 0.3, "distance": 5, "units": "ft"},
    "tokenVision": True,
    "fog": {"exploration": True, "overlay": None, "colors": {"explored": None, "unexplored": None}},
    "environment": {
        "darknessLevel": 0.3, "darknessLock": False,
        "globalLight": {"enabled": True, "alpha": 0.5, "bright": False, "color": None, "coloration": 1, "luminosity": 0, "saturation": 0, "contrast": 0, "shadows": 0, "darkness": {"min": 0, "max": 1}},
        "cycle": True,
        "base": {"hue": 0, "intensity": 0, "luminosity": 0, "saturation": 0, "shadows": 0},
        "dark": {"hue": 0.7138888888888889, "intensity": 0, "luminosity": -0.25, "saturation": 0, "shadows": 0}
    },
    "drawings": drawings, "tokens": [], "lights": lights, "notes": [], "sounds": [],
    "templates": [], "tiles": [], "walls": walls, "playlist": None, "playlistSound": None,
    "journal": None, "journalEntryPage": None, "folder": None, "sort": 0,
    "ownership": {"default": 0},
    "flags": {
        SCOPE: {
            "version": 16,
            "description": "Escape from the castle with the Sentient Spellbook. The party made a deal with the Grand Wizard of Shadowfen to steal the spellbook in return for potions of transformation. They start in the Magic Room; the spellbook has wiped their memory of the castle, so they do not remember how they got there. They must get the spellbook out safely through the Entrance Hall's south doors, and the spellbook is awake from the start and helps or hinders as it sees fit; destroying it fails the mission. Route: Magic Room → Antichamber → crypt passage → Crypt → secret corridor → Guard Hall or Library → Great Hall → Entrance Hall. 5 rooms plus entrance hall and crypt, linked by corridors. Library and Vault adjacent; Guard Hall and Armory adjacent. Entrance Hall leads to Great Hall. Vault exit door to Great Hall trapped. Vault has rune-seal puzzle (optional). Hidden secret corridor links Library to Guard Hall and opens into a crypt. Crypt east door leads in series to an Antichamber (four wizard statues, 900x300) and a Magic Room (spellbook lectern, floor sigils, 1200x300, party start). Rooms are 50% larger than v10; corridors are 1 square (100 px) wide and sit on grid lines. Wall decorations added and described in the GM room notes.",
            "escape": {
                "start": "Magic Room (1200x400 at (3400,0)-(4600,400)); party awake with their memory of the castle wiped by the spellbook, so they do not remember how they got there. They made a deal with the Grand Wizard of Shadowfen to steal the spellbook in return for potions of transformation. The spellbook is awake at the start and is why the party came; it must be gotten out safely. It helps or hinders as it sees fit and can leave the room with them (floating if willing, carried if not).",
                "goal": "Get the Sentient Spellbook out safely through the Entrance Hall south doors (1600,2400)-(1700,2400), leading out to the Mournwatch Wood (Part 2).",
                "route": [
                    "Magic Room west door (3400,100)-(3400,200)",
                    "Antichamber west door (2500,100)-(2500,200)",
                    "Crypt east door (2100,100)-(2100,200) via the crypt passage",
                    "Crypt door (1600,500)-(1700,500) into the secret corridor",
                    "Secret door to Guard Hall (2500,500)-(2500,600) or Library (900,500)-(900,600), DC 15 Perception",
                    "Guard Hall west door (2500,1000)-(2500,1100) to the east corridor, or Library east exit to the Great Hall",
                    "Great Hall south corridor (1600,1600)-(1700,1600) to the Entrance Hall, through the trapped north door (1600,1900)-(1700,1900)",
                    "Entrance Hall south doors (1600,2400)-(1700,2400)"
                ],
                "notes": "Players learn the castle layout by exploring. The Vault and Armory are optional; the Crypt Revenant and Antichamber statues only act if triggered. The Sentient Spellbook is the party's objective, not a fight to the death: it helps or hinders as it sees fit throughout the adventure, and destroying it fails the mission. The party came to steal it for the Grand Wizard of Shadowfen in return for potions of transformation; the spellbook has wiped their memory of the castle, so they do not remember how they got there.",
                "spellbook": {
                    "id": "sentient-spellbook",
                    "name": "Sentient Spellbook",
                    "room": "Magic Room",
                    "objective": "Get the Sentient Spellbook out of Castle Mournwatch safely, through the Entrance Hall south doors into the Mournwatch Wood, to claim the potions of transformation promised by the Grand Wizard of Shadowfen.",
                    "behavior": "Awake from the start and the reason the party came: they made a deal with the Grand Wizard of Shadowfen to steal it in return for potions of transformation. It has wiped the party's memory of Castle Mournwatch, including how they got there. It is a willful, ancient intelligence that helps or hinders as it sees fit throughout the adventure: casting spells for or against the party, sharing or withholding what it knows, keeping quiet or making noise. It can leave the Magic Room with the party (floating if willing, carried if not). Destroying it fails the mission."
                }
            },
            "rooms": {
                "1": "Library " + _rect_text("library"),
                "2": "Guard Hall " + _rect_text("guard"),
                "3": "Armory " + _rect_text("armory"),
                "4": "Great Hall " + _rect_text("hall"),
                "5": "Vault " + _rect_text("vault"),
                "6": "Entrance Hall " + _rect_text("entrance"),
                "7": "Crypt " + _rect_text("crypt"),
                "8": "Magic Room " + _rect_text("magic"),
                "9": "Antichamber " + _rect_text("antichamber"),
                "corridors": f"W library {_rect_text('w_lib')}; W vault {_rect_text('w_vault')}; E guard {_rect_text('e_guard')}; E armory {_rect_text('e_armory')}; S entrance {_rect_text('s_entrance')}; secret {_rect_text('secret')}; crypt door (1600,500)-(1700,500); crypt east passage {_rect_text('crypt_e')}"
            },
            "roomNotes": ROOM_NOTES + NEW_ROOM_NOTES,
            "trappedObjects": [
                {
                    "id": "library-spellbook",
                    "name": "Spellbook on the Library pedestal",
                    "room": "Library",
                    "at": [360, 650],
                    "trap": "Poison needle trap on the spellbook pedestal",
                    "trapDetail": "DC 15 Perception to spot; DC 15 Thieves' Tools to disable; Trigger: lift the spellbook; Effect: 2d6 poison damage (DC 15 Constitution save)."
                }
            ],
            "secretCorridor": {
                "id": "library-guard-secret",
                "name": "Hidden passage between Library and Guard Hall",
                "bounds": list(SPACES["secret"]),
                "doors": [
                    {"side": "Library", "c": [900, 500, 900, 600]},
                    {"side": "Guard Hall", "c": [2500, 500, 2500, 600]}
                ],
                "perceptionDC": 15,
                "crypt": {
                    "id": "castle-crypt",
                    "name": "Crypt",
                    "bounds": list(SPACES["crypt"]),
                    "door": [1600, 500, 1700, 500]
                }
            },
            "wallDecor": {
                "types": ["tapestry", "relief", "framed panel", "wall sconce"],
                "rooms": ["Library", "Vault", "Guard Hall", "Armory", "Great Hall",
                          "Entrance Hall", "Crypt", "secret corridor", "Magic Room", "Antichamber"],
                "describedIn": "roomNotes"
            },
            "puzzle": {
                "id": PUZZLE_ID,
                "name": "Seals of the Three Lights",
                "room": "Vault",
                "clue": "Dawn (Sun) - Dusk (Moon) - Guide (Star)",
                "solutionHash": "0x63be7036",
                "seals": [
                    {"rune": "sun", "glyph": "☀", "x": MAP(70, 1080)[0], "y": MAP(70, 1080)[1], "order": 1},
                    {"rune": "moon", "glyph": "☾", "x": MAP(300, 1080)[0], "y": MAP(300, 1080)[1], "order": 2},
                    {"rune": "star", "glyph": "✦", "x": MAP(530, 1080)[0], "y": MAP(530, 1080)[1], "order": 3}
                ],
                "unlocks": "Inner vault door (300,1800)-(400,1800)",
                "failure": "Alarm; seals reset."
            }
        }
    },
    "_stats": {
        "systemId": "pf2e", "systemVersion": "6.0.0", "coreVersion": "12.331",
        "createdTime": 1766012400000, "modifiedTime": 1766012400000, "lastModifiedBy": "GM00000000000000"
    }
}

# Rooms span (0,0)-(4600,2400) before the offset. The offset places them
# (100,100)-(4700,2500); the map is sized so the margin is equal on every side.
CENTRE_OFFSET = (100, 100)
ROOMS_W, ROOMS_H = 4600, 2400
COORD_TEXT = re.compile(r"\((\d+),\s?(\d+)\)")

def _shift_coords(node):
    ox, oy = CENTRE_OFFSET
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("x", "y") and isinstance(v, (int, float)) and not isinstance(v, bool):
                node[k] = _num(v + (ox if k == "x" else oy))
            elif k in ("c", "bounds", "at", "door") and isinstance(v, list) and v and all(isinstance(n, (int, float)) for n in v):
                node[k] = [_num(n + (ox if i % 2 == 0 else oy)) for i, n in enumerate(v)]
            else:
                _shift_coords(v)
    elif isinstance(node, list):
        for item in node:
            _shift_coords(item)

def _shift_text(node):
    ox, oy = CENTRE_OFFSET
    if isinstance(node, dict):
        for k, v in node.items():
            if isinstance(v, str):
                node[k] = COORD_TEXT.sub(lambda m: f"({int(m[1]) + ox},{int(m[2]) + oy})", v)
            else:
                _shift_text(v)
    elif isinstance(node, list):
        for i, item in enumerate(node):
            if isinstance(item, str):
                node[i] = COORD_TEXT.sub(lambda m: f"({int(m[1]) + ox},{int(m[2]) + oy})", item)
            else:
                _shift_text(item)

_shift_coords(scene)
_shift_text(scene)
MAP_W = ROOMS_W + 2 * CENTRE_OFFSET[0]
MAP_H = ROOMS_H + 2 * CENTRE_OFFSET[1]
scene["width"], scene["height"] = MAP_W, MAP_H
scene["initial"] = {"x": CENTRE_OFFSET[0] + 4000, "y": CENTRE_OFFSET[1] + 200, "scale": 0.3}
scene["flags"][SCOPE]["version"] = 25

out = Path(__file__).resolve().parent.parent / "scenes" / "castle-mournwatch.json"
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "w", encoding="utf-8", newline="\n") as f:
    json.dump(scene, f, indent=2, ensure_ascii=False)
    f.write("\n")

print(f"walls={len(walls)} doors={sum(1 for w in walls if w['door'] != 0)} drawings={len(drawings)} lights={len(lights)}")
print(out)
