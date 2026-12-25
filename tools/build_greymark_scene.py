"""Builds the Part 3 scene JSON: scenes/greymark-under-siege.json.

Part 3 follows the party off the Wayfarer's Road into Greymark, a way-village
on the road to Shadowfen, as a Shadowfen corpse-cart unleashes zombies.

  Greymark \u2014 Under Siege (one village square, five enterable buildings):
    1. Dawn Chapel          north-west   safe rally point, Sister Maren + 2 villagers
    2. The Wayfarer Inn     west         Dalla, 1 traveler, 1 child
    3. Miller's Millhouse   north-east   Tomas, Lysa, Joren
    4. Branik's Forge       south-west   Branik, Pell
    5. Mayor's Hall         south-east   Mayor Hesta + 2 villagers, cellar

  Objective: save as many of the 12 villagers as possible and stop the zombies
  by destroying or consecrating the Necrotic Shard in the shattered corpse-cart.

Run from the project folder:

    python tools/build_greymark_scene.py

Reuses the geometry helpers and SceneBuilder from tools/build_forest_scenes.py
so the generated document matches the Part 1 and Part 2 scene format. Scene
flags live under "escape-from-castle-mournwatch"; "greymark" holds the building
and objective data read by the Greymark Rescue macro.
"""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import build_forest_scenes as F  # noqa: E402

SCOPE = F.SCOPE
PART = 3
OUT = ROOT / "scenes"
EM = "\u2014"
AR = "\u2192"

SCENE_NAME = f"Greymark {EM} Under Siege"
SCENE_FILE = "greymark-under-siege.json"

# Village palette (dawn, smoke, wet timber)
INK = "#12110e"
MUD = "#3b352a"
MUD_DK = "#28241d"
MUD_LT = "#5a5040"
COBBLE = "#6c655a"
COBBLE_DK = "#46423c"
GRASS = "#2b3a24"
GRASS_LT = "#405233"
TIMBER = "#6b4b2c"
TIMBER_DK = "#3b2715"
PLASTER = "#8c8270"
STONE = "#6e665d"
STONE_HI = "#9a9286"
STONE_DK = "#3b3732"
ROOF = "#4b3428"
ROOF_HI = "#6a4a38"
SLATE = "#3c444a"
SLATE_HI = "#59646d"
GOLD = "#c9a24a"
TEXT = "#f3e9d2"
TITLE = "#ecd9a0"
BLOOD = "#59241f"
GREEN = "#5fd68a"
GREEN_DK = "#1d5235"
FIRE = "#ff9b40"

BUILDINGS = [
    {
        "id": "chapel", "name": "Dawn Chapel", "rect": (300, 200, 800, 600),
        "villagers": 2, "breakRound": 4, "lossRound": 6,
        "doors": {"s": [(500, 600)]},
        "roof": SLATE, "wall": STONE,
        "notes": "Sister Maren + 2 villagers sheltered inside. Sanctuary and font."
    },
    {
        "id": "inn", "name": "The Wayfarer Inn", "rect": (100, 800, 700, 1300),
        "villagers": 3, "breakRound": 3, "lossRound": 5,
        "doors": {"e": [(1000, 1100)]},
        "roof": ROOF, "wall": TIMBER,
        "notes": "Innkeeper Dalla, 1 traveler and 1 child upstairs. Oil lamp fire hazard."
    },
    {
        "id": "mill", "name": "Miller's Millhouse", "rect": (1700, 250, 2300, 700),
        "villagers": 3, "breakRound": 4, "lossRound": 6,
        "doors": {"w": [(450, 550)]},
        "roof": ROOF_HI, "wall": STONE,
        "notes": "Miller Tomas, daughter Lysa and farmhand Joren. Mill wheel lever trap."
    },
    {
        "id": "forge", "name": "Branik's Forge", "rect": (250, 1400, 800, 1750),
        "villagers": 2, "breakRound": 4, "lossRound": 6,
        "doors": {"n": [(500, 600)]},
        "roof": SLATE, "wall": STONE_DK,
        "notes": "Branik and apprentice Pell. Hot forge; shove foes into the coals."
    },
    {
        "id": "hall", "name": "Mayor's Hall", "rect": (1600, 1050, 2250, 1650),
        "villagers": 2, "breakRound": 6, "lossRound": 8,
        "doors": {"n": [(1850, 1950)], "w": [(1300, 1400)]},
        "roof": ROOF, "wall": TIMBER,
        "notes": "Mayor Hesta + 2 villagers hiding in the cellar. Husk guards the square outside."
    }
]

BY_ID = {b["id"]: b for b in BUILDINGS}
TOTAL_VILLAGERS = sum(b["villagers"] for b in BUILDINGS)


class VillageBuilder(F.SceneBuilder):
    def __init__(self, seed=301, width=2400, height=1800, nav_order=20):
        super().__init__(seed, "hunters-gate", width, height, nav_order)
        self.name = SCENE_NAME
        self.environment = F.env(0.36, 0.52, "#e4cba6", moon_hue=0.08)
        self.initial = {"x": 1200, "y": 1450, "scale": 0.44}
        self.backgroundColor = "#14120e"

    # gm_note uses the forest module's PART constant, so retag its output here.
    def gm_note(self, note):
        d = super().gm_note(note)
        d["flags"][SCOPE]["part"] = PART
        return d

    def hidden_note(self, text, x, y, w, h, color="#ff9a9a", flags=None, fs=12):
        d = super().hidden_note(text, x, y, w, h, color=color, flags=flags, fs=fs)
        d["flags"][SCOPE]["part"] = PART
        return d

    def ground(self):
        self.add(self.rect(0, 0, self.width, self.height, GRASS, stroke="#000000", sw=0))
        v = self.vis
        for _ in range(70):
            cx, cy = v.uniform(0, self.width), v.uniform(0, self.height)
            rx, ry = v.uniform(90, 260), v.uniform(60, 180)
            self.add(self.polygon(self.blob(cx, cy, rx, ry, 0.2), v.choice((GRASS_LT, MUD_DK, "#24321f")),
                                  alpha=v.uniform(0.16, 0.3)))
        for _ in range(120):
            x, y = v.uniform(0, self.width), v.uniform(0, self.height)
            self.add(self.ellipse(x, y, v.uniform(4, 9), v.uniform(3, 6),
                                  v.choice((MUD_LT, "#6d5a3a", "#4a5a2a")),
                                  stroke="#000000", sw=0, alpha=v.uniform(0.2, 0.45)))

    def cobble_square(self, x1, y1, x2, y2):
        self.add(self.rect(x1 - 12, y1 - 12, x2 - x1 + 24, y2 - y1 + 24, "#000000",
                           stroke="#000000", sw=0, alpha=0.25))
        self.add(self.rect(x1, y1, x2 - x1, y2 - y1, COBBLE_DK, stroke=MUD_DK, sw=3))
        for gy in range(y1 + 20, y2, 40):
            for gx in range(x1 + 20, x2, 50):
                ox = (gy // 40) % 2 * 20
                cx = gx + ox + self.deco.uniform(-3, 3)
                cy = gy + self.deco.uniform(-3, 3)
                if cx + 22 > x2 or cy + 18 > y2:
                    continue
                col = self.deco.choice((COBBLE, "#777066", "#5e5850", "#847b6e"))
                self.add(self.ellipse(cx - 21, cy - 9, 42, 18, col, stroke="#2d2a26", sw=1, alpha=0.85))

    def wall_line(self, x1, y1, x2, y2, spec, door=False):
        thick = 16 if spec["wall"] == STONE else 14
        self.add(self.line(x1, y1, x2, y2, INK, thick + 4, 1.0))
        self.add(self.line(x1, y1, x2, y2, spec["wall"], thick, 1.0))
        if y1 == y2:
            self.add(self.line(x1, y1 - thick * 0.22, x2, y2 - thick * 0.22,
                               F.shade(spec["wall"], 0.22), max(2, thick * 0.16), 0.7))
            for bx in range(int(min(x1, x2)) + 40, int(max(x1, x2)), 48):
                self.add(self.line(bx, y1 - thick / 2 + 2, bx, y1 + thick / 2 - 2,
                                   INK, 2, 0.45))
        elif x1 == x2:
            self.add(self.line(x1 - thick * 0.22, y1, x2 - thick * 0.22, y2,
                               F.shade(spec["wall"], 0.22), max(2, thick * 0.16), 0.7))
            for by in range(int(min(y1, y2)) + 40, int(max(y1, y2)), 48):
                self.add(self.line(x1 - thick / 2 + 2, by, x1 + thick / 2 - 2, by,
                                   INK, 2, 0.45))
        flags = {SCOPE: {"building": spec["id"], "part": PART,
                         "villageDoor": True if door else False}}
        self.wall(x1, y1, x2, y2, door=1 if door else 0, ds=0, flags=flags)

    def building(self, spec):
        x1, y1, x2, y2 = spec["rect"]
        w, h = x2 - x1, y2 - y1
        # Eaves shadow and floor
        self.add(self.rect(x1 - 20, y1 - 20, w + 40, h + 40, "#000000",
                           stroke="#000000", sw=0, alpha=0.35))
        self.add(self.rect(x1, y1, w, h, "#4a3c2b", stroke=INK, sw=3))
        # Plank / flagstone floor texture
        for gy in range(y1 + 28, y2, 36):
            self.add(self.line(x1 + 8, gy, x2 - 8, gy, "#2c2319", 1, 0.35))
        for gx in range(x1 + 40, x2, 80):
            self.add(self.line(gx, y1 + 8, gx, y2 - 8, "#2c2319", 1, 0.25))
        # Roof overhang strips on top and bottom (cutaway roof)
        for ry in (y1 - 18, y2 + 4):
            self.add(self.rect(x1 - 12, ry, w + 24, 14, spec["roof"], stroke=INK, sw=2))
            self.add(self.line(x1 - 8, ry + 3, x2 + 8, ry + 3, F.shade(spec["roof"], 0.25), 2, 0.6))
        # Exterior walls with door gaps
        doors = spec["doors"]
        sides = {
            "n": (x1, x2, y1, "h"), "s": (x1, x2, y2, "h"),
            "w": (y1, y2, x1, "v"), "e": (y1, y2, x2, "v")
        }
        for side, (a0, b0, fixed, orient) in sides.items():
            cuts = sorted((max(a0, s), min(b0, e)) for s, e in doors.get(side, []))
            cur = a0
            for s, e in cuts:
                if s > cur:
                    if orient == "h":
                        self.wall_line(cur, fixed, s, fixed, spec)
                    else:
                        self.wall_line(fixed, cur, fixed, s, spec)
                # Door leaf visual (open ajar)
                if orient == "h":
                    self.add(self.rect(s + 4, fixed - 5, e - s - 8, 10, "#2d1e10", stroke=INK, sw=2))
                    self.add(self.line(s + 8, fixed, e - 8, fixed, "#8a613a", 2, 0.6))
                else:
                    self.add(self.rect(fixed - 5, s + 4, 10, e - s - 8, "#2d1e10", stroke=INK, sw=2))
                    self.add(self.line(fixed, s + 8, fixed, e - 8, "#8a613a", 2, 0.6))
                if orient == "h":
                    self.wall_line(s, fixed, e, fixed, spec, door=True)
                else:
                    self.wall_line(fixed, s, fixed, e, spec, door=True)
                cur = e
            if cur < b0:
                if orient == "h":
                    self.wall_line(cur, fixed, b0, fixed, spec)
                else:
                    self.wall_line(fixed, cur, fixed, b0, spec)
        # Windows (visual only, glass panes)
        win_edges = []
        if "s" not in doors:
            win_edges.append((x1 + w * 0.28, y2, 46, 10))
        if "n" not in doors:
            win_edges.append((x1 + w * 0.62, y1, 46, 10))
        if "w" not in doors:
            win_edges.append((x1, y1 + h * 0.35, 10, 42))
        if "e" not in doors:
            win_edges.append((x2, y1 + h * 0.55, 10, 42))
        for wx, wy, ww, wh in win_edges:
            self.add(self.rect(wx - ww / 2, wy - wh / 2, ww, wh, "#2b3d3c", stroke=INK, sw=2))
            self.add(self.line(wx - ww / 2 + ww / 2, wy - wh / 2, wx - ww / 2 + ww / 2,
                               wy + wh / 2, "#9a9286", 1, 0.7))
        # Name plate
        self.add(self.plaque(spec["name"], x1 + 10, y1 - 52, min(w - 20, 260), 30, fs=18))

    def lamp(self, cx, cy, color="#ffb86b", dim=24, bright=8):
        self.add(self.ellipse(cx - 8, cy - 8, 16, 16, "#2a2118", stroke=INK, sw=2))
        self.add(self.ellipse(cx - 4, cy - 4, 8, 8, color, stroke="#000000", sw=0, alpha=0.9))
        self.add_light(cx, cy, dim, bright, color, anim="torch", alpha=0.38, speed=3, intensity=2)

    def well(self, cx, cy):
        self.add(self.ellipse(cx - 44, cy - 40, 96, 88, "#000000", stroke="#000000", sw=0, alpha=0.3))
        self.add(self.ellipse(cx - 40, cy - 40, 80, 80, STONE, stroke=INK, sw=3))
        self.add(self.ellipse(cx - 28, cy - 28, 56, 56, "#16262b", stroke=STONE_DK, sw=2))
        self.add(self.ellipse(cx - 18, cy - 18, 36, 36, "#2b5560", stroke="#000000", sw=0, alpha=0.55))
        for dx in (-36, 36):
            self.add(self.rect(cx + dx - 5, cy - 56, 10, 90, TIMBER_DK, stroke=INK, sw=1))
        self.add(self.line(cx - 42, cy - 56, cx + 42, cy - 56, TIMBER, 8))
        self.caption("Village well", cx - 50, cy + 50, 100)

    def corpse_cart(self, cx, cy):
        # Shattered black Shadowfen corpse-cart with the Necrotic Shard
        self.add(self.ellipse(cx - 120, cy - 70, 250, 150, "#000000", stroke="#000000", sw=0, alpha=0.4))
        self.add(self.rect(cx - 100, cy - 44, 200, 88, "#1c1a1f", stroke="#07070a", sw=3, rotation=8))
        self.add(self.rect(cx - 84, cy - 30, 168, 60, "#2d2830", stroke="#07070a", sw=1, alpha=0.75, rotation=8))
        for ox in (-60, -20, 25, 65):
            self.add(self.line(cx + ox - 5, cy - 26, cx + ox + 10, cy + 30, "#09080c", 3, 0.7))
        for wx, broken in ((cx - 105, True), (cx + 100, False)):
            self.add(self.ellipse(wx - 22, cy + 20, 44, 44, "#241f1c", stroke="#07070a", sw=3))
            self.add(self.outline(wx - 14, cy + 28, 28, 28, "#5b543e", 2, 0.6, ell=True))
            if broken:
                self.add(self.line(wx - 12, cy + 48, wx + 14, cy + 78, "#241f1c", 5))
        # Green necrotic glow and crystal
        for r, alpha in ((110, 0.14), (72, 0.24), (42, 0.38)):
            self.add(self.ellipse(cx - r / 2, cy - r * 0.42, r, r * 0.84, GREEN,
                                  stroke="#000000", sw=0, alpha=alpha))
        shard = self.add(self.polygon([(cx, cy - 28), (cx + 16, cy - 4), (cx + 8, cy + 22),
                                       (cx - 10, cy + 18), (cx - 16, cy - 6)],
                                      "#7affad", stroke="#1b6b42", sw=3))
        shard["flags"][SCOPE] = {"shard": True, "part": PART}
        self.add(self.line(cx, cy - 28, cx + 8, cy + 22, "#d4ffe4", 2, 0.8))
        self.add_light(cx, cy, 38, 12, GREEN, anim="pulse", alpha=0.45, speed=2, intensity=2)
        self.caption("Shattered corpse-cart", cx - 100, cy + 86, 200, tc="#a6f7c2")
        self.hidden_note("NECROTIC SHARD (objective): at (1550,900) in the shattered Shadowfen corpse-cart.\n"
                         "AC 13, 15 HP; immune poison/psychic/necrotic; vulnerable radiant; resistant to nonmagical weapons.\n"
                         "Destroying it (0 HP), or consecrating it at the Dawn Chapel font (action, DC 13 Religion; "
                         "automatic if Sister Maren is free), collapses every zombie in Greymark at the end of the round.\n"
                         "Each round on a 1-2 on d6, one corpse within 60 ft rises as a Zombie (max 3 added).",
                         1270, 560, 560, 100, color="#a6f7c2",
                         flags={"shard": True, "part": PART})

    def finish(self, description, greymark):
        scene = super().finish(description, {}, extra=None)
        flags = scene["flags"][SCOPE]
        flags.pop("forestTrail", None)
        flags["part"] = PART
        flags["greymark"] = greymark
        return scene


def build_greymark():
    b = VillageBuilder(301, 2400, 1800, nav_order=20)
    b.ground()

    # Wayfarer's Road (south) and Shadowfen Road (north) through the village square
    road = [(1200, 1800), (1200, 1580), (1200, 1380), (1200, 1180),
            (1200, 950), (1200, 700), (1200, 420), (1200, 0)]
    b.clearing(1200, 950, 460, 340, base=MUD_LT, mid=MUD)
    b.cobble_square(920, 720, 1480, 1180)
    b.path(road, 90, color=MUD_LT, edge=MUD_DK, center=MUD)
    b.path([(1200, 1140), (950, 1120), (700, 1060)], 44, color=MUD_LT, edge=MUD_DK)
    b.path([(1200, 1000), (900, 860), (690, 460)], 40, color=MUD_LT, edge=MUD_DK)
    b.path([(1200, 920), (1550, 900), (1700, 500)], 44, color=MUD_LT, edge=MUD_DK)
    b.path([(1200, 1250), (1100, 1350), (550, 1380)], 44, color=MUD_LT, edge=MUD_DK)
    b.path([(1200, 1250), (1600, 1300), (1900, 1050)], 44, color=MUD_LT, edge=MUD_DK)

    # Five buildings
    for spec in BUILDINGS:
        b.building(spec)

    # --- 1. Dawn Chapel interior ---
    cp = BY_ID["chapel"]["rect"]
    b.add(b.rect(cp[0] + 210, cp[1] + 50, 80, 30, "#8a6a44", stroke=INK, sw=2))  # altar
    b.add(b.rect(cp[0] + 226, cp[1] + 56, 48, 18, "#f0e5cb", stroke=GOLD, sw=1))
    for py in (cp[1] + 120, cp[1] + 180, cp[1] + 240):
        b.add(b.rect(cp[0] + 55, py, 70, 18, "#5b3d22", stroke=INK, sw=1))
        b.add(b.rect(cp[0] + 275, py, 70, 18, "#5b3d22", stroke=INK, sw=1))
    b.add(b.ellipse(cp[0] + 210, cp[1] + 205, 76, 76, STONE, stroke=INK, sw=3))
    b.add(b.ellipse(cp[0] + 222, cp[1] + 217, 52, 52, "#4e8fa0", stroke="#c7e8ed", sw=2, alpha=0.9))
    b.add(b.label("\u2727", cp[0] + 228, cp[1] + 222, 40, 40, fs=24, tc="#f3faf7"))
    b.caption("Consecration font", cp[0] + 168, cp[1] + 290, 130, tc="#c7e8ed")
    for lx, ly in ((365, 265), (735, 265), (550, 560)):
        b.lamp(lx, ly, "#ffe0a0", 30, 10)
    b.hidden_note("DAWN CHAPEL: Sister Maren (Acolyte ally, use Sister Maren stat block) + 2 villagers at (480,480) and (620,480).\n"
                  "SAFE RALLY POINT: bring rescued villagers here or off the south road. Font at (550,405) consecrates the shard "
                  "(DC 13 Religion, or Maren does it for free). Maren can stabilize one downed villager/PC once and casts cure wounds 1/day.\n"
                  "2 ZOMBIES at (650,680) and (760,700) batter the south door (500,600)-(600,600). Hold or clear them by round 4, "
                  "or the door gives way; by round 6 Maren is endangered.",
                  300, 640, 520, 92, color="#c7e8ed", flags={"building": "chapel", "part": PART})

    # --- 2. The Wayfarer Inn interior ---
    inn = BY_ID["inn"]["rect"]
    b.add(b.rect(inn[0] + 30, inn[1] + 40, 160, 36, TIMBER, stroke=INK, sw=2))  # bar
    b.lamp(inn[0] + 110, inn[1] + 58, "#ffd08a", 18, 6)  # oil lamp on the bar
    for tx, ty in ((220, 930), (420, 930), (250, 1030), (470, 1030)):
        b.add(b.ellipse(tx - 26, ty - 18, 52, 36, "#5c3c20", stroke=INK, sw=2))
    b.add(b.rect(inn[0] + 30, inn[1] + 200, 90, 90, "#3a2514", stroke=INK, sw=2))  # hearth
    b.add(b.ellipse(inn[0] + 60, inn[1] + 235, 44, 36, FIRE, stroke="#8a2a08", sw=1, alpha=0.9))
    b.lamp(inn[0] + 75, inn[1] + 235, "#ff9b40", 26, 9)
    # Upstairs partition + stairs
    b.wall(inn[0] + 20, 1080, inn[0] + 260, 1080, flags={SCOPE: {"building": "inn", "part": PART}})
    b.wall(inn[0] + 360, 1080, inn[2] - 20, 1080, flags={SCOPE: {"building": "inn", "part": PART}})
    b.wall(inn[0] + 260, 1080, inn[0] + 360, 1080, door=1, ds=0,
           flags={SCOPE: {"building": "inn", "villageDoor": True, "part": PART}})
    for sy in range(1090, 1280, 22):
        b.add(b.line(inn[0] + 40, sy, inn[0] + 150, sy, "#9a7346", 3, 0.65))
    b.add(b.rect(inn[0] + 400, 1140, 120, 60, "#6b4c30", stroke=INK, sw=2))  # bed
    b.add(b.rect(inn[0] + 405, 1146, 50, 24, "#d8cbb0", stroke="#8a7c66", sw=1))
    b.lamp(520, 1200, "#ffd08a", 24, 8)
    b.caption("Upstairs", 360, 1240, 90)
    b.hidden_note("THE WAYFARER INN: Innkeeper Dalla (430,900), 1 traveler (340,980), 1 child (450,1200 upstairs).\n"
                  "2 ZOMBIES in the common room (260,900) and (520,980); 1 more arrives at the stairs (720,1180) on round 3.\n"
                  "Oil lamp on the bar: an action to dash it into a 5-ft square deals 1d6 fire (zombies catch fire; fire suppresses any "
                  "special regeneration). Barricading the stair door (360,1080)-(460,1080) takes DC 12 Athletics and buys 2 rounds.\n"
                  "The upstairs window (east wall, y≈1075) can be used as an escape route with a 50-ft rope.",
                  130, 1320, 540, 100, color="#ffe0a0", flags={"building": "inn", "part": PART})

    # --- 3. Miller's Millhouse interior ---
    ml = BY_ID["mill"]["rect"]
    b.wall(ml[0] + 20, 500, ml[0] + 240, 500, flags={SCOPE: {"building": "mill", "part": PART}})
    b.wall(ml[0] + 340, 500, ml[2] - 20, 500, flags={SCOPE: {"building": "mill", "part": PART}})
    b.wall(ml[0] + 240, 500, ml[0] + 340, 500, door=1, ds=0,
           flags={SCOPE: {"building": "mill", "villageDoor": True, "part": PART}})
    for sy in range(510, 680, 22):
        b.add(b.line(ml[0] + 40, sy, ml[0] + 150, sy, "#9a7346", 3, 0.65))
    b.add(b.ellipse(ml[0] + 240, ml[1] + 140, 100, 100, "#7a7268", stroke=INK, sw=3))
    b.add(b.ellipse(ml[0] + 260, ml[1] + 160, 60, 60, "#4e4842", stroke=INK, sw=2))
    b.add(b.rect(ml[0] + 430, ml[1] + 70, 100, 60, "#6b4c30", stroke=INK, sw=2))
    b.add(b.rect(ml[0] + 440, ml[1] + 76, 48, 24, "#d8cbb0", stroke="#8a7c66", sw=1))
    # Mill wheel outside west wall
    wx, wy = 1640, 460
    b.add(b.ellipse(wx - 62, wy - 62, 124, 124, "#3d2c19", stroke=INK, sw=4))
    b.add(b.ellipse(wx - 48, wy - 48, 96, 96, "#1d2c30", stroke=INK, sw=2))
    for i in range(8):
        a = math.tau * i / 8
        b.add(b.line(wx, wy, wx + math.cos(a) * 58, wy + math.sin(a) * 58, "#8a613a", 5, 0.9))
    b.add(b.ellipse(wx - 12, wy - 12, 24, 24, TIMBER_DK, stroke=INK, sw=2))
    b.caption("Mill wheel", wx - 55, wy + 72, 110)
    b.lamp(1900, 420, "#ffd08a", 26, 9)
    b.lamp(2100, 600, "#ffd08a", 20, 6)
    b.hidden_note("MILLER'S MILLHOUSE: Miller Tomas (1900,400), daughter Lysa (2100,600 loft), farmhand Joren (2200,600 loft).\n"
                  "2 ZOMBIES below (1850,380) and (2080,400). Mill wheel lever at (1800,460): a bonus action turns the wheel; "
                  "a creature in the wheel space (1640,460) or adjacent millrace makes a DC 13 Strength save or takes 1d10 bludgeoning "
                  "and falls prone/restrained. Starting the wheel is loud: 1 roaming Zombie investigates on round 2.\n"
                  "The millrace is 10 ft deep; a failed DC 13 Acrobatics check while crossing causes 1d6 bludgeoning.",
                  1710, 720, 560, 100, color="#ffe0a0", flags={"building": "mill", "part": PART})

    # --- 4. Branik's Forge interior ---
    fg = BY_ID["forge"]["rect"]
    b.add(b.rect(fg[0] + 30, fg[1] + 60, 120, 80, "#2c2825", stroke=INK, sw=3))  # forge hearth
    b.add(b.ellipse(fg[0] + 70, fg[1] + 90, 70, 46, FIRE, stroke="#9a2a05", sw=2, alpha=0.95))
    b.lamp(fg[0] + 90, fg[1] + 100, "#ff7a2a", 32, 12)
    b.add(b.rect(fg[0] + 210, fg[1] + 85, 56, 34, "#34363a", stroke=INK, sw=2))  # anvil
    b.add(b.rect(fg[0] + 400, fg[1] + 50, 100, 40, "#4a3520", stroke=INK, sw=2))  # tool rack
    b.add(b.ellipse(fg[0] + 460, fg[1] + 230, 76, 52, "#2b4a52", stroke=INK, sw=2))  # quench trough
    b.caption("Hot forge", fg[0] + 45, fg[1] + 150, 90, tc="#ffbe8a")
    b.hidden_note("BRANIK'S FORGE: Branik (380,1550) and apprentice Pell (650,1600). 2 ZOMBIES outside the north door at "
                  "(620,1350) and (760,1380).\n"
                  "HOT FORGE at (390,1550): shove or push a creature into the coals (DC 13 Dexterity save, 2d6 fire damage on failure, "
                  "or 1d6 on success). Branik can hand a PC a hammer or spare blade if freed. If Branik fights, use the Greymark Villager "
                  "stat block with a +3 hammer (1d6+1 bludgeoning).",
                  250, 1770, 560, 100, color="#ffbe8a", flags={"building": "forge", "part": PART})

    # --- 5. Mayor's Hall interior ---
    hl = BY_ID["hall"]["rect"]
    b.add(b.rect(hl[0] + 40, hl[1] + 60, 240, 40, TIMBER, stroke=INK, sw=2))  # head table
    for tx in (hl[0] + 120, hl[0] + 420):
        b.add(b.rect(tx, hl[1] + 180, 110, 36, "#5c3c20", stroke=INK, sw=2))
    b.flower(hl[0] + 200, hl[1] + 80)
    for sx, sy in ((1750, 1450), (1830, 1480), (2140, 1250), (2180, 1320)):
        b.sack(sx, sy, 18)
    # Cellar hatch
    b.add(b.rect(1980, 1430, 120, 90, "#2d2116", stroke=INK, sw=3))
    for hy in (1450, 1480, 1510):
        b.add(b.line(1986, hy, 2094, hy, "#6b4b2c", 3, 0.8))
    b.add(b.ellipse(2034, 1470, 18, 18, GOLD, stroke=INK, sw=2))
    b.caption("Cellar hatch", 1970, 1532, 140, tc="#ffd27f")
    b.lamp(1900, 1120, "#ffd08a", 30, 10)
    b.lamp(1750, 1500, "#ffd08a", 22, 7)
    b.hidden_note("MAYOR'S HALL: Mayor Hesta (2050,1500) + 2 villagers (1950,1550) and (2150,1550) hiding in the cellar.\n"
                  "DC 10 Perception spots the cellar hatch (1980,1430)-(2100,1520); it holds until round 6, when the "
                  "Corpse-Cart Husk or a Zombie breaks it open unless the party has cleared the hall.\n"
                  "The Husk and its 2 Zombie guards are outside near the corpse-cart (1550,900); see the Shard note.",
                  1610, 1670, 600, 92, color="#ffd27f", flags={"building": "hall", "part": PART})

    # --- Village square props ---
    b.well(1040, 860)
    # Overturned market stall
    b.add(b.rect(920, 1090, 126, 70, "#6b4423", stroke=INK, sw=2, rotation=12))
    b.add(b.line(940, 1100, 1030, 1150, TIMBER_DK, 4))
    b.sack(960, 1190, 14)
    b.crate(860, 1130, 44, 40)
    b.barrel(1320, 1100)
    b.cart_wreck(1350, 690)
    # Corpse-cart and Necrotic Shard
    b.corpse_cart(1550, 900)
    # lampposts along the road
    for lx, ly in ((1110, 1290), (1290, 1290), (1110, 620), (1290, 620)):
        b.lamp(lx, ly, "#ffb86b", 28, 9)

    # Outskirts: fences, bushes, dead trees
    gaps = {"south": [(1100, 1300)], "north": [(1100, 1300)]}
    b.boundary_walls(gaps)
    for fx1, fy1, fx2, fy2 in ((0, 700, 100, 700), (0, 1300, 100, 1300),
                               (2300, 800, 2400, 800), (800, 0, 800, 100),
                               (1600, 0, 1600, 100), (900, 1700, 900, 1800),
                               (1500, 1700, 1500, 1800)):
        b.add(b.line(fx1, fy1, fx2, fy2, TIMBER_DK, 6))
    for tx, ty, tr in ((120, 160, 46), (2150, 100, 44), (130, 1720, 42), (2320, 1760, 48),
                       (950, 260, 36), (1480, 220, 34), (1450, 1520, 32), (950, 1580, 30)):
        b.tree(tx, ty, tr, collide=True, kind="dead", tone=(tx + ty) % 4)
    for bx, by, br in ((220, 700, 18), (860, 640, 16), (1460, 640, 18), (1650, 760, 16),
                       (900, 1320, 20), (1450, 1340, 18), (850, 1740, 16), (1520, 1760, 20)):
        b.bush(bx, by, br, (bx + by) % 4)
    b.scatter_tufts((40, 40, 2360, 1760), 70,
                    paths=[road], path_clear=60,
                    avoid=[(280, 180, 560, 460), (80, 780, 660, 560), (1680, 230, 660, 500),
                           (230, 1380, 600, 400), (1580, 1030, 700, 660), (900, 700, 600, 500)])

    # Labels and signpost
    b.signpost(1260, 1620, ["Wayfarer's Road " + AR + " Warden's Gate",
                            "Shadowfen Road " + AR + " North"], w=270)
    b.add(b.label(AR + " Wayfarer's Road " + EM + " Warden's Gate", 960, 1730, 420, 24,
                  fs=13, tc="#e8dcc0"))
    b.add(b.label(AR + " Shadowfen Road", 1040, 30, 280, 24, fs=13, tc="#e8dcc0"))
    b.add(b.plaque(f"Greymark {EM} Under Siege", 900, 120, 540, 40, fs=24))
    b.hidden_note("ROAMING ZOMBIES: 1 Zombie prowls the square (1200,1030) at the start. The mill wheel or cart crash draws "
                  "1 more from the Shadowfen Road (1200,200) on round 2. Saved villagers are those escorted to the Dawn Chapel "
                  "or off the south road; track them with the Greymark Rescue macro.",
                  920, 1220, 560, 66, color="#ff9a9a", flags={"encounter": "roaming-zombies", "part": PART})

    # --- GM notes ---
    b.gm_note({
        "key": "greymark-overview",
        "title": f"Part 3 {EM} Greymark Under Siege",
        "read": "The road drops into Greymark, a small way-village of timber and thatch. Smoke hangs low. "
                "A black wagon lies shattered beside the square, green light pulsing from a cracked crystal among the corpses. "
                "Villagers pound on doors and cry from windows as shambling figures drag themselves through the mud. "
                "From somewhere ahead, a child screams.",
        "gm": "GOAL: Save as many of the 12 villagers as possible and stop the zombies. OBJECTIVE: destroy or consecrate the "
              "Necrotic Shard in the shattered Shadowfen corpse-cart at (1550,900). While the shard pulses, the dead keep rising. "
              "FIVE BUILDINGS: Dawn Chapel (NW, safe rally + font), The Wayfarer Inn (W), Miller's Millhouse (NE), "
              "Branik's Forge (SW), Mayor's Hall (SE, cellar). Run the Greymark Rescue macro to track villagers saved/overrun, "
              "round pressure and shard status. STAGE THE FIGHT: keep 2-4 zombies active at a time; villagers and barricades buy "
              "rounds. South road leads back to The Warden's Gate; north road leads onward to Shadowfen once the village is safe.",
        "x": 56, "y": 52, "w": 640
    })
    b.gm_note({
        "key": "greymark-shard",
        "title": "The Necrotic Shard & Stopping the Zombies",
        "read": "Green light throbs inside the cracked black crystal. Every dead body near the cart twitches.",
        "gm": "SHARD: object at (1550,900), AC 13, 15 HP, immune poison/psychic/necrotic, vulnerable radiant, resistant to "
              "nonmagical weapon damage. DESTROY: reduce to 0 HP. CONSECRATE: carry it to the Dawn Chapel font at (550,405) and "
              "use an action with DC 13 Religion (automatic if Sister Maren is free and present), or pour holy water on it "
              "(Sister Maren carries 2 vials). Either way every zombie in Greymark collapses inert at the end of the round, and "
              "the Corpse-Cart Husk loses its Shardbound regen. ESCALATION: at the end of each round roll d6; on 1-2 one corpse "
              "within 60 ft of the shard rises as a Zombie (max +3 total). Spellbook angle: the corpse-cart bears the Grand Wizard of "
              "Shadowfen's rune, so the bargain that sent the party here has a darker edge; the spellbook can help or hinder as usual.",
        "x": 1710, "y": 52, "w": 640
    })
    b.gm_note({
        "key": "greymark-encounters",
        "title": "Zombies, Husk & Ally",
        "read": "The dead shamble between the houses, drawn toward the green light and the living.",
        "gm": "10 ZOMBIES initially: Chapel 2 (650,680),(760,700); Inn 2 (260,900),(520,980); Mill 2 (1850,380),(2080,400); "
              "Forge 2 (620,1350),(760,1380); Hall/shard 1 (1700,1000); square roamer 1 (1200,1030). Spawn 1 more at the Inn "
              "stairs (720,1180) on round 3 and 1 from the north road (1200,200) on round 2 if the mill wheel or cart is noisy. "
              "Zombie: CR 1/4, AC 8, HP 15, Speed 20, slam +3 (1d6+1), Undead Fortitude (Con save DC 5 + damage unless radiant or "
              "critical). CORPSE-CART HUSK (CR 2): AC 11, HP 59, Speed 25, slam +6 (2d8+4), Necrotic Burst (Recharge 5-6; 10-ft "
              "radius, DC 12 Con, 2d6 necrotic). It starts at (1620,890) and is Shardbound while within 30 ft of the shard "
              "(advantage on saves, regains 5 HP at start of turn). SISTER MAREN (CR 1/4, ally): AC 13, HP 13, sacred flame +4 "
              "(1d8 radiant), cure wounds 1/day, 2 holy water vials; she will not abandon the chapel while zombies threaten it. "
              "For 3 PCs use 7 Zombies and Husk HP 45. See docs/encounters.md.",
        "x": 56, "y": 870, "w": 640
    })
    b.gm_note({
        "key": "greymark-rewards",
        "title": "Rescue Score & Rewards",
        "read": "As the green light dies, the first clear bell rings from the Dawn Chapel.",
        "gm": "COUNT villagers saved out of 12: Chapel 2, Inn 3, Mill 3, Forge 2, Mayor's Hall 2. Sister Maren is an ally, not "
              "counted in the 12. 0-3 grim survival, 4-7 hard-won, 8-11 heroic, 12 everyone saved. REWARDS: Mayor Hesta gives 75 gp "
              "and a silver moon-charm (1 use: advantage on one death save) if she survives; Sister Maren gives 2 vials of holy water "
              "if the chapel stands; the Wayfarer Inn offers free lodging and a rumour that Shadowfen's dead-wagons travel the north "
              "road by night. If the Husk is destroyed, 20 gp in blackened Shadowfen coins and a lead-lined rune plate can be found "
              "in the wreck. ONWARD: the north road continues to Shadowfen (future chapter); south returns to The Warden's Gate.",
        "x": 1710, "y": 870, "w": 640
    })

    greymark = {
        "version": 1,
        "sceneName": SCENE_NAME,
        "totalVillagers": TOTAL_VILLAGERS,
        "shard": {
            "name": "Necrotic Shard",
            "x": 1550, "y": 900,
            "ac": 13, "hp": 15,
            "consecrateFont": {"x": 550, "y": 405, "dc": 13},
            "effect": "Destroy or consecrate to collapse all zombies at the end of the round"
        },
        "rallyPoint": {"name": "Dawn Chapel", "x": 550, "y": 405},
        "buildings": [
            {
                "id": s["id"], "name": s["name"], "rect": list(s["rect"]),
                "villagers": s["villagers"], "breakRound": s["breakRound"],
                "lossRound": s["lossRound"], "notes": s["notes"]
            }
            for s in BUILDINGS
        ],
        "npcs": [
            {"name": "Sister Maren", "x": 550, "y": 400, "role": "ally"},
            {"name": "Innkeeper Dalla", "x": 430, "y": 900, "role": "villager"},
            {"name": "Miller Tomas", "x": 1900, "y": 400, "role": "villager"},
            {"name": "Branik", "x": 380, "y": 1550, "role": "villager"},
            {"name": "Mayor Hesta", "x": 2050, "y": 1500, "role": "villager"}
        ],
        "encounters": [
            {"id": "corpse-cart-husk", "name": "Corpse-Cart Husk", "x": 1620, "y": 890,
             "summary": "CR 2 undead boss, Shardbound while within 30 ft of the shard"},
            {"id": "zombie", "name": "Greymark Zombies", "count": 10,
             "summary": "2 Chapel, 2 Inn, 2 Mill, 2 Forge, 1 Hall/shard, 1 square; 2 more can spawn"}
        ]
    }

    return b.finish(
        "Part 3, scene 1 of 1. Greymark under siege: a village square shattered by a Shadowfen corpse-cart, "
        "five enterable buildings with trapped villagers, a Necrotic Shard objective and a Corpse-Cart Husk.",
        greymark
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    scene = build_greymark()
    path = OUT / SCENE_FILE
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(scene, f, indent=2, ensure_ascii=False)
        f.write("\n")
    doors = sum(1 for w in scene["walls"] if w["door"] != 0)
    print(f"{path.name}: walls={len(scene['walls'])} doors={doors} "
          f"drawings={len(scene['drawings'])} lights={len(scene['lights'])}")


if __name__ == "__main__":
    main()
