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

# Village palette (cold dawn, hearth smoke, wet timber, necrotic emerald)
INK = "#12110e"
MUD = "#433b2e"
MUD_DK = "#2b251d"
MUD_LT = "#635744"
GRAVEL = "#756a58"
COBBLE = "#6d665c"
COBBLE_HI = "#888073"
COBBLE_DK = "#393631"
GRASS_BASE = "#22301d"
GRASS = "#2b3c24"
GRASS_LT = "#3f5332"
MOSS = "#4a6334"
TIMBER = "#6e4c2c"
TIMBER_LT = "#8c653e"
TIMBER_DK = "#3b2715"
PLASTER = "#988d79"
STONE = "#6e675f"
STONE_HI = "#9c9488"
STONE_DK = "#3d3934"
ROOF = "#54392a"
ROOF_HI = "#75513d"
SLATE = "#3d464d"
SLATE_HI = "#5d6a74"
IRON = "#484d54"
IRON_DK = "#22252a"
STEEL = "#b6bec7"
PAPER = "#e6dcc3"
STRAW = "#bfa054"
CLOTH_RED = "#742222"
CLOTH_BLUE = "#243b63"
CLOTH_GOLD = "#b8923a"
GOLD = "#c9a24a"
TEXT = "#f3e9d2"
TITLE = "#ecd9a0"
BLOOD = "#59241f"
GREEN = "#5fd68a"
GREEN_HI = "#b6ffd0"
GREEN_DK = "#194f32"
FIRE = "#ff9b40"
WATER_DK = "#13323d"
WATER = "#1c4957"
WATER_MID = "#286273"
WATER_HI = "#62a7b8"

BUILDINGS = [
    {
        "id": "chapel", "name": "Dawn Chapel", "rect": (300, 200, 800, 600),
        "villagers": 2, "breakRound": 4, "lossRound": 6,
        "doors": {"s": [(500, 600)]},
        "roof": SLATE, "wall": STONE, "style": "stone",
        "plaque": (310, 144, 210),
        "notes": "Sister Maren + 2 villagers sheltered inside. Sanctuary and font."
    },
    {
        "id": "inn", "name": "The Wayfarer Inn", "rect": (100, 800, 700, 1300),
        "villagers": 3, "breakRound": 3, "lossRound": 5,
        "doors": {"e": [(1000, 1100)]},
        "roof": ROOF, "wall": TIMBER, "style": "timber",
        "plaque": (110, 744, 246),
        "notes": "Innkeeper Dalla, 1 traveler and 1 child upstairs. Oil lamp fire hazard."
    },
    {
        "id": "mill", "name": "Miller's Millhouse", "rect": (1700, 250, 2300, 700),
        "villagers": 3, "breakRound": 4, "lossRound": 6,
        "doors": {"w": [(450, 550)]},
        "roof": ROOF_HI, "wall": STONE, "style": "stone",
        "plaque": (1710, 194, 256),
        "notes": "Miller Tomas, daughter Lysa and farmhand Joren. Mill wheel lever trap."
    },
    {
        "id": "forge", "name": "Branik's Forge", "rect": (250, 1400, 800, 1750),
        "villagers": 2, "breakRound": 4, "lossRound": 6,
        "doors": {"n": [(500, 600)]},
        "roof": SLATE, "wall": STONE_DK, "style": "stone",
        "plaque": (258, 1344, 215),
        "notes": "Branik and apprentice Pell. Hot forge; shove foes into the coals."
    },
    {
        "id": "hall", "name": "Mayor's Hall", "rect": (1600, 1050, 2250, 1650),
        "villagers": 2, "breakRound": 6, "lossRound": 8,
        "doors": {"n": [(1850, 1950)], "w": [(1300, 1400)]},
        "roof": ROOF, "wall": TIMBER, "style": "timber",
        "plaque": (1630, 994, 206),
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

    # -- convenience geometry & furniture primitives ------------------------
    def disc(self, cx, cy, rx, ry=None, fill="#000000", stroke=INK, alpha=1.0,
             sw=2, rotation=0):
        ry = rx if ry is None else ry
        return self.ellipse(cx - rx, cy - ry, 2 * rx, 2 * ry, fill, stroke=stroke,
                            alpha=alpha, sw=sw, rotation=rotation)

    def drop_shadow(self, x, y, w, h, ell=False, off=4, alpha=0.34, rotation=0):
        fn = self.ellipse if ell else self.rect
        self.add(fn(x + off, y + off, w, h, "#000000", stroke="#000000", sw=0,
                    alpha=alpha, rotation=rotation))

    def wood_surface(self, x, y, w, h, fill=TIMBER, step=9, rotation=0):
        self.drop_shadow(x, y, w, h, off=4, alpha=0.34, rotation=rotation)
        self.add(self.rect(x, y, w, h, fill, stroke=INK, sw=2, rotation=rotation))
        if rotation == 0:
            grain_col = F.shade(fill, -0.38)
            if w >= h:
                for gy in range(int(y + step), int(y + h - 3), step):
                    self.add(self.line(x + 4, gy, x + w - 4, gy, grain_col, 1, 0.45))
            else:
                for gx in range(int(x + step), int(x + w - 3), step):
                    self.add(self.line(gx, y + 4, gx, y + h - 4, grain_col, 1, 0.45))
            self.add(self.outline(x + 3, y + 3, w - 6, h - 6, F.shade(fill, 0.22), 1, 0.55))

    def chair(self, cx, cy, facing="s", cushion=CLOTH_RED):
        self.drop_shadow(cx - 10, cy - 10, 20, 20, off=3, alpha=0.3)
        self.add(self.rect(cx - 10, cy - 10, 20, 20, "#754f2d", stroke=INK, sw=2))
        if cushion:
            self.add(self.rect(cx - 6, cy - 6, 12, 12, cushion, stroke="#000000", sw=0, alpha=0.88))
        back = {
            "s": (cx - 11, cy - 13, 22, 5),
            "n": (cx - 11, cy + 8, 22, 5),
            "e": (cx - 13, cy - 11, 5, 22),
            "w": (cx + 8, cy - 11, 5, 22),
        }[facing]
        self.add(self.rect(*back, TIMBER_DK, stroke=INK, sw=2))

    def stool(self, cx, cy, r=8.5):
        self.drop_shadow(cx - r, cy - r, 2 * r, 2 * r, ell=True, off=3, alpha=0.3)
        self.add(self.disc(cx, cy, r, fill="#7a5430", stroke=INK, sw=2))
        self.add(self.outline(cx - r + 3, cy - r + 3, 2 * r - 6, 2 * r - 6,
                              TIMBER_LT, 1, 0.6, ell=True))

    def wall_banner(self, x, y, w, h, fill=CLOTH_RED, trim=GOLD, side="n"):
        if side == "n":
            pts = [(x, y), (x + w, y), (x + w, y + h), (x + w / 2, y + h - 8), (x, y + h)]
        else:
            pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x + 7, y + h / 2)]
        self.add(self.polygon([(px + 2, py + 3) for px, py in pts], "#000000", alpha=0.32))
        self.add(self.polygon(pts, fill, stroke="#240b0b", sw=1.5))
        cx, cy = x + w / 2, y + h * 0.45
        self.add(self.polygon([(cx, cy - 5), (cx + 5, cy), (cx, cy + 5), (cx - 5, cy)],
                              trim, stroke="#6e5110", sw=1))

    def rug(self, x, y, w, h, fill=CLOTH_RED, trim=GOLD, ell=False):
        dk = F.shade(fill, -0.36)
        if ell:
            self.add(self.ellipse(x, y, w, h, fill, stroke="#240b0b", sw=2, alpha=0.94))
            self.add(self.outline(x + 7, y + 7, w - 14, h - 14, trim, 2, 0.8, ell=True))
            self.add(self.outline(x + 14, y + 14, w - 28, h - 28, dk, 3, 0.85, ell=True))
            return
        self.add(self.rect(x, y, w, h, fill, stroke="#22100d", sw=2, alpha=0.94))
        self.add(self.outline(x + 5, y + 5, w - 10, h - 10, trim, 2, 0.82))
        if min(w, h) >= 44:
            self.add(self.outline(x + 10, y + 10, w - 20, h - 20, dk, 2, 0.85))
        long_x = w >= h
        short = min(w, h)
        n = max(1, round(max(w, h) / max(36, short * 1.7)))
        for i in range(n):
            cx = x + (w * (i + 0.5) / n if long_x else w / 2)
            cy = y + (h / 2 if long_x else h * (i + 0.5) / n)
            rx, ry = short * 0.28, short * 0.24
            self.add(self.polygon([(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)],
                                  dk, stroke=trim, sw=1))
        fringe = "#d9c693"
        if long_x:
            for fy in range(int(y + 5), int(y + h - 3), 9):
                self.add(self.line(x - 4, fy, x, fy, fringe, 1, 0.75))
                self.add(self.line(x + w, fy, x + w + 4, fy, fringe, 1, 0.75))
        else:
            for fx in range(int(x + 5), int(x + w - 3), 9):
                self.add(self.line(fx, y - 4, fx, y, fringe, 1, 0.75))
                self.add(self.line(fx, y + h, fx, y + h + 4, fringe, 1, 0.75))

    def plate(self, cx, cy, r=6):
        self.add(self.disc(cx, cy, r, fill="#d8d0bf", stroke="#696154", sw=1))
        self.add(self.outline(cx - r * 0.5, cy - r * 0.5, r, r, "#a59c8c", 1, 0.75, ell=True))

    def mug(self, cx, cy):
        self.add(self.disc(cx, cy, 4.5, fill="#8a8f96", stroke="#34373c", sw=1))
        self.add(self.disc(cx, cy, 2.6, fill="#c79b3b", stroke="#000000", sw=0, alpha=0.85))

    def candle_dot(self, cx, cy):
        self.add(self.disc(cx, cy, 4.5, fill="#efe3c4", stroke="#6d5a34", sw=1))
        self.add(self.disc(cx, cy, 2.0, fill="#ffb84d", stroke="#000000", sw=0))

    def paper_sheet(self, x, y, w=18, h=22, rot=0):
        self.add(self.rect(x, y, w, h, PAPER, stroke="#8f826a", sw=1, rotation=rot))

    def bed(self, x, y, w, h, blanket=CLOTH_BLUE, pillow_side="w"):
        self.wood_surface(x, y, w, h, fill="#634326", step=10)
        self.add(self.rect(x + 5, y + 5, w - 10, h - 10, "#cfc3a8", stroke="#8a7e68", sw=1))
        if pillow_side == "w":
            self.add(self.rect(x + 8, y + 8, 22, h - 16, "#efe7d4", stroke="#9c907a", sw=1))
            self.add(self.rect(x + 32, y + 6, w - 38, h - 12, blanket, stroke=F.shade(blanket, -0.4), sw=1))
            self.add(self.line(x + 36, y + 8, x + 36, y + h - 8, "#e6dcc5", 3, 0.85))
        else:
            self.add(self.rect(x + 8, y + 8, w - 16, 20, "#efe7d4", stroke="#9c907a", sw=1))
            self.add(self.rect(x + 6, y + 30, w - 12, h - 36, blanket, stroke=F.shade(blanket, -0.4), sw=1))
            self.add(self.line(x + 8, y + 33, x + w - 8, y + 33, "#e6dcc5", 3, 0.85))

    def chest_box(self, x, y, w, h):
        self.wood_surface(x, y, w, h, fill="#684323", step=8)
        for bx in (x + w * 0.2, x + w * 0.8 - 4):
            self.add(self.rect(bx, y, 4, h, IRON, stroke=IRON_DK, sw=1))
        self.add(self.rect(x + w / 2 - 4, y + h - 7, 8, 6, GOLD, stroke="#6e5110", sw=1))

    def bookcase_unit(self, x, y, w, h, back="w"):
        self.drop_shadow(x, y, w, h, off=3)
        self.add(self.rect(x, y, w, h, TIMBER_DK, stroke=INK, sw=2))
        self.add(self.rect(x + 4, y + 4, w - 8, h - 8, "#1c130b", stroke="#000000", sw=0))
        palette = ("#7a2e22", "#2e4a6b", "#3c5a2e", "#7c632e", "#563263", "#8a6636")
        vertical = h > w
        pos = (y + 6) if vertical else (x + 6)
        end = (y + h - 6) if vertical else (x + w - 6)
        depth_max = (w if vertical else h) - 10
        idx = 0
        while pos < end - 4:
            t = 6 + (idx % 3) * 2
            col = palette[idx % len(palette)]
            depth = depth_max * (0.76 + (idx % 3) * 0.1)
            if vertical:
                bx = x + 5 if back == "w" else x + w - 5 - depth
                self.add(self.rect(bx, pos, depth, min(t, end - pos) - 1, col,
                                   stroke=F.shade(col, -0.5), sw=1))
            else:
                by = y + 5 if back == "n" else y + h - 5 - depth
                self.add(self.rect(pos, by, min(t, end - pos) - 1, depth, col,
                                   stroke=F.shade(col, -0.5), sw=1))
            pos += t + (3 if idx % 6 == 5 else 0)
            idx += 1

    def staircase(self, x, y, w, h, treads=8):
        self.add(self.rect(x, y, w, h, "#221911", stroke=INK, sw=2, alpha=0.85))
        step_h = h / treads
        for i in range(treads):
            sy = y + i * step_h
            shade_f = -0.18 + 0.34 * (i / max(1, treads - 1))
            col = F.shade("#785533", shade_f)
            self.add(self.rect(x + 6, sy + 1, w - 12, step_h - 2, col, stroke="#2d1e11", sw=1))
            self.add(self.line(x + 8, sy + 2, x + w - 8, sy + 2, F.shade(col, 0.22), 1, 0.7))
        for rx in (x + 3, x + w - 3):
            self.add(self.line(rx, y, rx, y + h, TIMBER_DK, 5))
            self.add(self.line(rx - 1, y, rx - 1, y + h, TIMBER_LT, 1.5, 0.6))
            for py in (y + 3, y + h - 3):
                self.add(self.disc(rx, py, 5, fill=TIMBER, stroke=INK, sw=1))

    def post_fence(self, pts, post_step=58):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            self.add(self.line(x1 + 3, y1 + 4, x2 + 3, y2 + 4, "#000000", 7, 0.28))
            self.add(self.line(x1, y1, x2, y2, TIMBER_DK, 6))
            self.add(self.line(x1, y1 - 1, x2, y2 - 1, TIMBER_LT, 2, 0.55))
            dist = math.hypot(x2 - x1, y2 - y1)
            steps = max(1, int(round(dist / post_step)))
            for i in range(steps + 1):
                t = i / steps
                px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                self.add(self.disc(px, py, 5.5, fill=TIMBER, stroke=INK, sw=1.5))

    def dry_stone_wall(self, pts):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            self.add(self.line(x1 + 3, y1 + 4, x2 + 3, y2 + 4, "#000000", 11, 0.3))
            self.add(self.line(x1, y1, x2, y2, STONE_DK, 10))
            self.add(self.line(x1, y1, x2, y2, STONE, 7))
            dist = math.hypot(x2 - x1, y2 - y1)
            steps = max(2, int(dist // 22))
            for i in range(steps):
                t = (i + 0.5) / steps
                px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                self.add(self.disc(px, py, 4.4, 3.5,
                                   fill=STONE_HI if i % 2 == 0 else COBBLE,
                                   stroke=STONE_DK, sw=1))

    # -- outdoor terrain, water & square ------------------------------------
    def ground(self):
        self.add(self.rect(0, 0, self.width, self.height, GRASS_BASE, stroke="#000000", sw=0))
        v = self.vis
        for _ in range(66):
            cx, cy = v.uniform(0, self.width), v.uniform(0, self.height)
            rx, ry = v.uniform(100, 300), v.uniform(70, 210)
            col = v.choice((GRASS, GRASS, GRASS_LT, MOSS, MUD_DK, "#1d2a19"))
            self.add(self.polygon(self.blob(cx, cy, rx, ry, 0.22), col,
                                  alpha=v.uniform(0.18, 0.34)))
        # Trodden village earth aprons under the square and building yards
        for cx, cy, rx, ry in (
            (1200, 960, 560, 410),
            (550, 430, 330, 270),
            (410, 1040, 370, 310),
            (1990, 475, 370, 285),
            (525, 1565, 340, 235),
            (1925, 1345, 410, 360),
        ):
            self.add(self.polygon(self.blob(cx, cy, rx, ry, 0.12), "#302b22", alpha=0.45))
            self.add(self.polygon(self.blob(cx, cy, rx * 0.84, ry * 0.84, 0.14), MUD, alpha=0.32))
        for _ in range(96):
            x, y = v.uniform(0, self.width), v.uniform(0, self.height)
            self.add(self.ellipse(x, y, v.uniform(4, 9), v.uniform(3, 6),
                                  v.choice((MUD_LT, "#6d5a3a", "#4a5c2d", STONE_DK)),
                                  stroke="#000000", sw=0, alpha=v.uniform(0.22, 0.48)))

    def millrace_stream(self):
        pts = [
            (1640, -10), (1640, 130), (1640, 255), (1640, 460),
            (1640, 595), (1695, 725), (1860, 778), (2120, 798), (2410, 810),
        ]
        samples = self.smooth(pts, steps=8)
        normals = self._frame(samples)
        hw = 27
        self.add(self.polygon(self.band(samples, normals, -hw - 12, hw + 12), "#000000", alpha=0.28))
        self.add(self.polygon(self.band(samples, normals, -hw - 7, hw + 7), "#4f493a", alpha=0.95))
        self.add(self.polygon(self.band(samples, normals, -hw, hw), WATER_DK, alpha=1.0))
        self.add(self.polygon(self.band(samples, normals, -hw * 0.78, hw * 0.78), WATER, alpha=0.95))
        self.add(self.polygon(self.band(samples, normals, -hw * 0.4, hw * 0.4), WATER_MID, alpha=0.75))
        # Current ripples along the channel
        for i in range(2, len(samples) - 3, 4):
            (x1, y1), (x2, y2) = samples[i], samples[i + 2]
            nx, ny = normals[i]
            off = ((i // 4) % 3 - 1) * 8
            self.add(self.line(x1 + nx * off, y1 + ny * off,
                               x2 + nx * off, y2 + ny * off, WATER_HI, 2, 0.36))
        # Dressed stone millrace flume walls beside Miller's Millhouse
        for fx in (1606, 1674):
            self.add(self.rect(fx - 5, 245, 10, 355, STONE, stroke=INK, sw=2))
            for sy in range(260, 595, 32):
                self.add(self.line(fx - 4, sy, fx + 4, sy, STONE_DK, 1.5, 0.65))
        # Whitewater spray & foam around the mill wheel (1640, 460)
        for ox, oy, rx, ry, a in (
            (0, 44, 20, 10, 0.42), (-8, -46, 17, 9, 0.34),
            (6, 62, 15, 8, 0.32), (-8, -62, 13, 7, 0.26),
        ):
            self.add(self.disc(1640 + ox, 460 + oy, rx, ry, fill="#cceef5",
                               stroke="#000000", sw=0, alpha=a))
        # Stream-bank boulders
        for rx, ry, rr in ((1598, 110, 12), (1684, 165, 14), (1765, 738, 13),
                           (1960, 760, 15), (2210, 835, 14)):
            self.rock(rx, ry, rr, int(rx + ry) % 3, collide=False)

    def millrace_bridge(self):
        # Sturdy plank footbridge (y=508..558) aligned cleanly below the mill wheel into the door
        bx, by, bw, bh = 1594, 508, 92, 50
        self.drop_shadow(bx, by, bw, bh, off=4, alpha=0.4)
        self.add(self.rect(bx, by + 3, bw, 7, TIMBER_DK, stroke=INK, sw=1))
        self.add(self.rect(bx, by + bh - 10, bw, 7, TIMBER_DK, stroke=INK, sw=1))
        plank_w = bw / 7
        for i in range(7):
            px = bx + i * plank_w
            col = TIMBER if i % 2 == 0 else F.shade(TIMBER, 0.1)
            self.add(self.rect(px + 1, by, plank_w - 1, bh, col, stroke=INK, sw=1.5))
            self.add(self.line(px + 3, by + 4, px + 3, by + bh - 4, TIMBER_LT, 1, 0.45))
        for ry in (by + 2, by + bh - 2):
            self.add(self.line(bx - 2, ry, bx + bw + 2, ry, TIMBER_DK, 4.5))
            self.add(self.line(bx - 2, ry - 1, bx + bw + 2, ry - 1, TIMBER_LT, 1.5, 0.6))
            for px in (bx + 2, bx + bw / 2, bx + bw - 2):
                self.add(self.disc(px, ry, 4, fill=TIMBER, stroke=INK, sw=1))

    def cobble_square(self, x1, y1, x2, y2):
        w, h = x2 - x1, y2 - y1
        # Mud transition halo & paved stone road-mouth aprons
        self.add(self.rect(x1 - 14, y1 - 14, w + 28, h + 28, "#231f19",
                           stroke="#000000", sw=0, alpha=0.4))
        for ax, ay, aw, ah in (
            (1148, y1 - 14, 104, 18),  # north road mouth
            (1148, y2 - 4, 104, 18),   # south road mouth
            (x1 - 12, 1022, 16, 56),   # inn lane mouth
            (x2 - 4, 912, 16, 54),     # east hall/cart mouth
        ):
            self.add(self.rect(ax, ay, aw, ah, COBBLE_DK, stroke=INK, sw=2))
        # Mortar base
        self.add(self.rect(x1, y1, w, h, COBBLE_DK, stroke=INK, sw=3))
        # Dressed stone curb blocks framing the square
        curb = 14
        for cx in range(x1, x2, 40):
            cw = min(40, x2 - cx)
            col = STONE if (cx // 40) % 2 == 0 else F.shade(STONE, -0.1)
            self.add(self.rect(cx, y1, cw, curb, col, stroke=INK, sw=1.5))
            self.add(self.rect(cx, y2 - curb, cw, curb, col, stroke=INK, sw=1.5))
        for cy in range(y1 + curb, y2 - curb, 38):
            ch = min(38, y2 - curb - cy)
            col = STONE if (cy // 38) % 2 == 0 else F.shade(STONE, -0.1)
            self.add(self.rect(x1, cy, curb, ch, col, stroke=INK, sw=1.5))
            self.add(self.rect(x2 - curb, cy, curb, ch, col, stroke=INK, sw=1.5))
        self.add(self.outline(x1 + curb, y1 + curb, w - 2 * curb, h - 2 * curb,
                              STONE_HI, 1.5, 0.45))

        # Interlocking varied flagstones across the plaza interior
        tones = (COBBLE, "#787166", "#5c564e", COBBLE_HI, "#655f55", "#7f7668")
        row_idx = 0
        gy = y1 + curb + 4
        while gy < y2 - curb - 20:
            rh = 26 + (row_idx % 3) * 4
            gx = x1 + curb + 4 + (row_idx % 2) * 18
            col_idx = 0
            while gx < x2 - curb - 24:
                rw = 36 + ((row_idx * 3 + col_idx * 5) % 4) * 6
                if gx + rw > x2 - curb - 4:
                    rw = x2 - curb - 4 - gx
                if rw >= 20:
                    jx = self.deco.uniform(-1.2, 1.2)
                    jy = self.deco.uniform(-1.0, 1.0)
                    col = tones[(row_idx * 7 + col_idx * 3 + int(abs(jx) * 5)) % len(tones)]
                    self.add(self.rect(gx + jx, gy + jy, rw - 3, rh - 3, col,
                                       stroke="#272420", sw=1, alpha=0.9))
                gx += rw + 2
                col_idx += 1
            gy += rh + 2
            row_idx += 1

        # Central crossroads compass ring at (1200, 950)
        mcx, mcy = 1200, 950
        self.add(self.disc(mcx, mcy, 58, fill="#4c4740", stroke=INK, sw=2, alpha=0.88))
        self.add(self.outline(mcx - 48, mcy - 48, 96, 96, STONE_HI, 2, 0.55, ell=True))
        self.add(self.disc(mcx, mcy, 24, fill="#635c52", stroke=STONE_DK, sw=2, alpha=0.92))
        for i in range(8):
            a = math.tau * i / 8
            r_in = 24 if i % 2 == 0 else 30
            self.add(self.line(mcx + math.cos(a) * r_in, mcy + math.sin(a) * r_in,
                               mcx + math.cos(a) * 54, mcy + math.sin(a) * 54,
                               STONE_HI if i % 2 == 0 else STONE_DK, 2, 0.65))

        # Muddy wagon tracks & moss patches breaking up the stone symmetry
        for off in (-22, 22):
            self.add(self.line(1200 + off, y1 + 4, 1200 + off, y2 - 4, MUD_DK, 5, 0.25))
        for mx, my, mr in ((948, 748, 16), (1446, 756, 18), (946, 1152, 15),
                           (1442, 1146, 17), (1120, 815, 13)):
            self.add(self.disc(mx, my, mr, mr * 0.7, fill=MOSS, stroke="#000000",
                               sw=0, alpha=0.36))

    # -- buildings (two-pass: floors -> interior props -> crisp walls/roofs) --
    def building_floor(self, spec):
        x1, y1, x2, y2 = spec["rect"]
        w, h = x2 - x1, y2 - y1
        bid = spec["id"]

        # Eaves ground shadow
        self.add(self.rect(x1 - 22, y1 - 20, w + 48, h + 44, "#000000",
                           stroke="#000000", sw=0, alpha=0.38))

        # Exterior threshold doorsteps
        for side, spans in spec["doors"].items():
            for s, e in spans:
                span = e - s
                if side == "s":
                    self.add(self.rect(s - 6, y2, span + 12, 20, STONE, stroke=INK, sw=2))
                    self.add(self.line(s - 2, y2 + 10, e + 2, y2 + 10, STONE_DK, 1.5, 0.7))
                elif side == "n":
                    self.add(self.rect(s - 6, y1 - 20, span + 12, 20, STONE, stroke=INK, sw=2))
                    self.add(self.line(s - 2, y1 - 10, e + 2, y1 - 10, STONE_DK, 1.5, 0.7))
                elif side == "e":
                    self.add(self.rect(x2, s - 6, 20, span + 12, TIMBER_DK, stroke=INK, sw=2))
                    self.add(self.rect(x2 + 2, s - 3, 14, span + 6, TIMBER, stroke=INK, sw=1))
                elif side == "w":
                    self.add(self.rect(x1 - 20, s - 6, 20, span + 12, STONE, stroke=INK, sw=2))
                    self.add(self.line(x1 - 10, s - 2, x1 - 10, e + 2, STONE_DK, 1.5, 0.7))

        # Distinct interior floor material per building
        if bid == "chapel":
            self.add(self.rect(x1, y1, w, h, "#46474f", stroke=INK, sw=2))
            for ty in range(y1, y2, 50):
                for tx in range(x1, x2, 100):
                    ox = 50 if (ty // 50) % 2 else 0
                    sx = tx + ox
                    if sx < x2:
                        self.add(self.rect(sx + 1, ty + 1, min(48, x2 - sx - 2),
                                           min(48, y2 - ty - 2), "#50515a",
                                           stroke="#000000", sw=0, alpha=0.65))
            for ty in range(y1 + 50, y2, 50):
                self.add(self.line(x1 + 4, ty, x2 - 4, ty, "#2d2e34", 1.5, 0.5))
            for tx in range(x1 + 50, x2, 50):
                self.add(self.line(tx, y1 + 4, tx, y2 - 4, "#2d2e34", 1.5, 0.45))
        elif bid == "inn":
            self.add(self.rect(x1, y1, w, 1080 - y1, "#543b24", stroke=INK, sw=2))
            self.add(self.rect(x1, 1080, w, y2 - 1080, "#62472d", stroke=INK, sw=2))
            for row, gy in enumerate(range(y1 + 25, y2, 25)):
                self.add(self.line(x1 + 6, gy, x2 - 6, gy, "#2d1e11", 1.2, 0.48))
                offset = (row % 3) * 42
                for gx in range(x1 + 48 + offset, x2 - 20, 120):
                    self.add(self.line(gx, gy - 25, gx, gy, "#2d1e11", 1, 0.35))
        elif bid == "mill":
            self.add(self.rect(x1, y1, w, 500 - y1, "#524d46", stroke=INK, sw=2))
            for ty in range(y1 + 50, 500, 50):
                self.add(self.line(x1 + 6, ty, x2 - 6, ty, "#33302b", 1.5, 0.45))
            for tx in range(x1 + 60, x2, 60):
                self.add(self.line(tx, y1 + 6, tx, 496, "#33302b", 1.2, 0.38))
            self.add(self.rect(x1 + 6, 484, w - 12, 16, "#000000", stroke="#000000",
                               sw=0, alpha=0.28))
            self.add(self.rect(x1, 500, w, y2 - 500, "#5e462c", stroke=INK, sw=2))
            for gy in range(525, y2, 25):
                self.add(self.line(x1 + 6, gy, x2 - 6, gy, "#322314", 1.2, 0.48))
        elif bid == "forge":
            self.add(self.rect(x1, y1, w, h, "#343230", stroke=INK, sw=2))
            for ty in range(y1, y2, 50):
                for tx in range(x1, x2, 110):
                    ox = 55 if (ty // 50) % 2 else 0
                    sx = tx + ox
                    if sx < x2:
                        self.add(self.rect(sx + 2, ty + 2, min(51, x2 - sx - 4),
                                           min(46, y2 - ty - 4), "#3e3b38",
                                           stroke="#22201e", sw=1, alpha=0.75))
            self.add(self.disc(355, 1515, 115, 95, fill="#1a1614", stroke="#000000",
                               sw=0, alpha=0.55))
            self.add(self.disc(355, 1515, 88, 72, fill="#ff6a1a", stroke="#000000",
                               sw=0, alpha=0.18))
        elif bid == "hall":
            self.add(self.rect(x1, y1, w, h, "#544e47", stroke=INK, sw=2))
            pad = 28
            self.add(self.rect(x1 + pad, y1 + pad, w - 2 * pad, h - 2 * pad, "#4d3927",
                               stroke="#2c2015", sw=2))
            for gy in range(y1 + pad + 26, y2 - pad, 26):
                self.add(self.line(x1 + pad + 4, gy, x2 - pad - 4, gy, "#2d2014", 1, 0.42))
            for gx in range(x1 + pad + 70, x2 - pad, 70):
                self.add(self.line(gx, y1 + pad + 4, gx, y2 - pad - 4, "#2d2014", 1, 0.26))

        # Subtle interior ambient shadow along outer walls for 3D depth
        sh = 12
        self.add(self.rect(x1 + 4, y1 + 4, w - 8, sh, "#000000", stroke="#000000", sw=0, alpha=0.22))
        self.add(self.rect(x1 + 4, y2 - 4 - sh, w - 8, sh, "#000000", stroke="#000000", sw=0, alpha=0.18))
        self.add(self.rect(x1 + 4, y1 + 4, sh, h - 8, "#000000", stroke="#000000", sw=0, alpha=0.2))
        self.add(self.rect(x2 - 4 - sh, y1 + 4, sh, h - 8, "#000000", stroke="#000000", sw=0, alpha=0.18))

    def wall_line(self, x1, y1, x2, y2, spec, door=False):
        is_stone = spec["style"] == "stone"
        thick = 16 if is_stone else 14
        if not door:
            self.add(self.line(x1, y1, x2, y2, INK, thick + 5, 1.0))
            if is_stone:
                self.add(self.line(x1, y1, x2, y2, spec["wall"], thick, 1.0))
                hi = F.shade(spec["wall"], 0.24)
                if y1 == y2:
                    self.add(self.line(x1, y1 - thick * 0.22, x2, y2 - thick * 0.22,
                                       hi, max(2, thick * 0.17), 0.72))
                    for bx in range(int(min(x1, x2)) + 40, int(max(x1, x2)) - 12, 46):
                        self.add(self.line(bx, y1 - thick / 2 + 2, bx, y1 + thick / 2 - 2,
                                           INK, 2, 0.5))
                elif x1 == x2:
                    self.add(self.line(x1 - thick * 0.22, y1, x2 - thick * 0.22, y2,
                                       hi, max(2, thick * 0.17), 0.72))
                    for by in range(int(min(y1, y2)) + 40, int(max(y1, y2)) - 12, 46):
                        self.add(self.line(x1 - thick / 2 + 2, by, x1 + thick / 2 - 2, by,
                                           INK, 2, 0.5))
            else:
                self.add(self.line(x1, y1, x2, y2, TIMBER_DK, thick, 1.0))
                self.add(self.line(x1, y1, x2, y2, PLASTER, thick - 6, 0.92))
                if y1 == y2:
                    for bx in range(int(min(x1, x2)) + 48, int(max(x1, x2)) - 14, 56):
                        self.add(self.rect(bx - 4, y1 - thick / 2, 8, thick, TIMBER_DK,
                                           stroke=INK, sw=1))
                elif x1 == x2:
                    for by in range(int(min(y1, y2)) + 48, int(max(y1, y2)) - 14, 56):
                        self.add(self.rect(x1 - thick / 2, by - 4, thick, 8, TIMBER_DK,
                                           stroke=INK, sw=1))
        flags = {SCOPE: {"building": spec["id"], "part": PART,
                         "villageDoor": True if door else False}}
        self.wall(x1, y1, x2, y2, door=1 if door else 0, ds=0, flags=flags)

    def _roof_eaves_strip(self, x, y, w, h, roof_col, horizontal=True):
        self.add(self.rect(x, y, w, h, roof_col, stroke=INK, sw=2))
        hi = F.shade(roof_col, 0.25)
        dk = F.shade(roof_col, -0.3)
        if horizontal:
            self.add(self.line(x + 3, y + 3, x + w - 3, y + 3, hi, 2, 0.6))
            for sx in range(int(x + 22), int(x + w - 6), 24):
                self.add(self.line(sx, y + 2, sx, y + h - 2, dk, 1.5, 0.55))
        else:
            self.add(self.line(x + 3, y + 3, x + 3, y + h - 3, hi, 2, 0.6))
            for sy in range(int(y + 22), int(y + h - 6), 24):
                self.add(self.line(x + 2, sy, x + w - 2, sy, dk, 1.5, 0.55))

    def building_shell(self, spec):
        x1, y1, x2, y2 = spec["rect"]
        w, h = x2 - x1, y2 - y1
        bid = spec["id"]
        roof = spec["roof"]
        doors = spec["doors"]

        # Cutaway roof overhang trim around all 4 sides (split cleanly around doors)
        ew = 13
        for side, fixed_rect in (
            ("n", lambda a, b: (a, y1 - ew - 5, b - a, ew, True)),
            ("s", lambda a, b: (a, y2 + 5, b - a, ew, True)),
            ("w", lambda a, b: (x1 - ew - 5, a, ew, b - a, False)),
            ("e", lambda a, b: (x2 + 5, a, ew, b - a, False)),
        ):
            a0, b0 = (x1 - 12, x2 + 12) if side in ("n", "s") else (y1 - 6, y2 + 6)
            cuts = sorted((max(a0, s - 8), min(b0, e + 8)) for s, e in doors.get(side, []))
            cur = a0
            for s, e in cuts:
                if s > cur + 12:
                    rx, ry, rw, rh, horz = fixed_rect(cur, s)
                    self._roof_eaves_strip(rx, ry, rw, rh, roof, horz)
                cur = e
            if b0 > cur + 12:
                rx, ry, rw, rh, horz = fixed_rect(cur, b0)
                self._roof_eaves_strip(rx, ry, rw, rh, roof, horz)

        # Exterior walls & doors (exact wall generation order preserved)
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
                # Door jambs + wooden door leaf & iron hinges
                if orient == "h":
                    self.add(self.rect(s + 5, fixed - 6, e - s - 10, 12, "#7d532b",
                                       stroke=INK, sw=2))
                    self.add(self.line(s + 10, fixed, e - 10, fixed, "#b07f4e", 2, 0.7))
                    self.add(self.line((s + e) / 2, fixed - 5, (s + e) / 2, fixed + 5, INK, 2, 0.8))
                    for jx in (s, e):
                        self.add(self.rect(jx - 6, fixed - 9, 12, 18, TIMBER_DK, stroke=INK, sw=2))
                    self.wall_line(s, fixed, e, fixed, spec, door=True)
                else:
                    self.add(self.rect(fixed - 6, s + 5, 12, e - s - 10, "#7d532b",
                                       stroke=INK, sw=2))
                    self.add(self.line(fixed, s + 10, fixed, e - 10, "#b07f4e", 2, 0.7))
                    self.add(self.line(fixed - 5, (s + e) / 2, fixed + 5, (s + e) / 2, INK, 2, 0.8))
                    for jy in (s, e):
                        self.add(self.rect(fixed - 9, jy - 6, 18, 12, TIMBER_DK, stroke=INK, sw=2))
                    self.wall_line(fixed, s, fixed, e, spec, door=True)
                cur = e
            if cur < b0:
                if orient == "h":
                    self.wall_line(cur, fixed, b0, fixed, spec)
                else:
                    self.wall_line(fixed, cur, fixed, b0, spec)

        # Corner stone quoins / heavy oak corner posts
        q = 18 if spec["style"] == "stone" else 16
        qcol = STONE_HI if spec["style"] == "stone" else TIMBER_DK
        for cx, cy in ((x1, y1), (x2, y1), (x1, y2), (x2, y2)):
            self.add(self.rect(cx - q / 2, cy - q / 2, q, q, qcol, stroke=INK, sw=2))

        # Windows (stained glass on Dawn Chapel, warm leaded glass on houses)
        glass = "#5b8cc4" if bid == "chapel" else "#486e75"
        glow_col = "#9ec4ff" if bid == "chapel" else "#ffd996"
        win_specs = []
        if "n" not in doors:
            win_specs.append((x1 + w * 0.3, y1, 52, 12, "n"))
            win_specs.append((x1 + w * 0.72, y1, 52, 12, "n"))
        if "s" not in doors:
            win_specs.append((x1 + w * 0.32, y2, 52, 12, "s"))
            win_specs.append((x1 + w * 0.7, y2, 52, 12, "s"))
        if "w" not in doors:
            win_specs.append((x1, y1 + h * 0.32, 12, 48, "w"))
            if h >= 450 and bid not in ("inn", "forge"):
                win_specs.append((x1, y1 + h * 0.72, 12, 48, "w"))
        if "e" not in doors:
            win_specs.append((x2, y1 + h * 0.34, 12, 48, "e"))
            if h >= 450:
                win_specs.append((x2, y1 + h * 0.74, 12, 48, "e"))
        elif bid == "inn":
            # Upstairs east escape window specifically mentioned in GM notes
            win_specs.append((x2, 1185, 12, 52, "e"))

        for wx, wy, ww, wh, side in win_specs:
            if side == "n":
                pts = [(wx - ww / 2, wy + 8), (wx + ww / 2, wy + 8),
                       (wx + ww * 0.75, wy + 40), (wx - ww * 0.75, wy + 40)]
            elif side == "s":
                pts = [(wx - ww / 2, wy - 8), (wx + ww / 2, wy - 8),
                       (wx + ww * 0.75, wy - 40), (wx - ww * 0.75, wy - 40)]
            elif side == "w":
                pts = [(wx + 8, wy - wh / 2), (wx + 8, wy + wh / 2),
                       (wx + 40, wy + wh * 0.75), (wx + 40, wy - wh * 0.75)]
            else:
                pts = [(wx - 8, wy - wh / 2), (wx - 8, wy + wh / 2),
                       (wx - 40, wy + wh * 0.75), (wx - 40, wy - wh * 0.75)]
            self.add(self.polygon(pts, glow_col, alpha=0.14 if bid == "chapel" else 0.11))
            self.add(self.rect(wx - ww / 2, wy - wh / 2, ww, wh, glass, stroke=INK, sw=2))
            if ww > wh:
                for mx in (wx - ww * 0.17, wx + ww * 0.17):
                    self.add(self.line(mx, wy - wh / 2, mx, wy + wh / 2, "#c8c0b0", 1.5, 0.8))
            else:
                for my in (wy - wh * 0.17, wy + wh * 0.17):
                    self.add(self.line(wx - ww / 2, my, wx + ww / 2, my, "#c8c0b0", 1.5, 0.8))

        # Exterior masonry chimneys on hearth buildings
        if bid == "inn":
            self.chimney(x1 - 22, 995, 24, 54)
        elif bid == "forge":
            self.chimney(x1 - 22, 1472, 26, 62, dark=True)
        elif bid == "hall":
            self.chimney(x2 - 2, 1196, 24, 58)

    def chimney(self, x, y, w, h, dark=False):
        base = "#3a3633" if dark else STONE
        self.drop_shadow(x, y, w, h, off=5, alpha=0.4)
        self.add(self.rect(x, y, w, h, base, stroke=INK, sw=2))
        self.add(self.outline(x + 3, y + 3, w - 6, h - 6, STONE_HI, 1, 0.5))
        self.add(self.disc(x + w / 2, y + h / 2, min(w, h) * 0.26, fill="#151311",
                           stroke=STONE_DK, sw=2))

    def interior_partition_visual(self, x1, x2, door_x1, door_x2, y):
        for sx, ex in ((x1, door_x1), (door_x2, x2)):
            self.add(self.line(sx, y, ex, y, INK, 14, 1.0))
            self.add(self.line(sx, y, ex, y, TIMBER, 9, 1.0))
            self.add(self.line(sx, y - 2, ex, y - 2, TIMBER_LT, 2, 0.65))
        self.add(self.rect(door_x1 + 4, y - 5, door_x2 - door_x1 - 8, 10, "#7d532b",
                           stroke=INK, sw=2))
        self.add(self.line(door_x1 + 8, y, door_x2 - 8, y, "#b07f4e", 1.5, 0.7))
        for jx in (door_x1, door_x2):
            self.add(self.rect(jx - 5, y - 7, 10, 14, TIMBER_DK, stroke=INK, sw=1.5))

    # -- lights & landmark props --------------------------------------------
    def lamp(self, cx, cy, color="#ffb86b", dim=24, bright=8, post=False):
        if post:
            self.add(self.disc(cx, cy, 32, fill=color, stroke="#000000", sw=0, alpha=0.11))
            self.add(self.disc(cx + 3, cy + 4, 13, fill="#000000", stroke="#000000",
                               sw=0, alpha=0.32))
            self.add(self.disc(cx, cy, 12, fill=IRON_DK, stroke=INK, sw=2))
            self.add(self.outline(cx - 8, cy - 8, 16, 16, IRON, 1.5, 0.75, ell=True))
        self.add(self.disc(cx, cy, 16, fill=color, stroke="#000000", sw=0, alpha=0.18))
        self.add(self.disc(cx, cy, 7.5, fill="#2a2118", stroke=INK, sw=2))
        self.add(self.disc(cx, cy, 4.2, fill=color, stroke="#000000", sw=0, alpha=0.95))
        self.add_light(cx, cy, dim, bright, color, anim="torch", alpha=0.38, speed=3, intensity=2)

    def well(self, cx, cy):
        self.add(self.disc(cx, cy, 58, fill="#524d45", stroke=STONE_DK, sw=2, alpha=0.9))
        self.add(self.outline(cx - 50, cy - 50, 100, 100, STONE_HI, 1.5, 0.45, ell=True))
        self.add(self.disc(cx + 4, cy + 5, 43, fill="#000000", stroke="#000000", sw=0, alpha=0.35))
        self.add(self.disc(cx, cy, 41, fill=STONE, stroke=INK, sw=3))
        for i in range(12):
            a = math.tau * i / 12
            self.add(self.line(cx + math.cos(a) * 28, cy + math.sin(a) * 28,
                               cx + math.cos(a) * 40, cy + math.sin(a) * 40, INK, 1.8, 0.65))
        self.add(self.outline(cx - 36, cy - 36, 72, 72, STONE_HI, 2, 0.6, ell=True))
        self.add(self.disc(cx, cy, 28, fill="#112229", stroke=STONE_DK, sw=2))
        self.add(self.disc(cx - 3, cy - 3, 20, fill="#25515e", stroke="#000000", sw=0, alpha=0.7))
        self.add(self.outline(cx - 14, cy - 14, 26, 26, "#7ac0d0", 1.5, 0.45, ell=True))
        for dx in (-35, 35):
            self.add(self.rect(cx + dx - 6, cy - 10, 12, 20, TIMBER_DK, stroke=INK, sw=2))
        self.add(self.rect(cx - 42, cy - 5, 84, 10, TIMBER, stroke=INK, sw=2))
        self.add(self.line(cx - 38, cy - 2, cx + 38, cy - 2, TIMBER_LT, 2, 0.65))
        self.add(self.disc(cx + 12, cy + 12, 8, fill=TIMBER_DK, stroke=INK, sw=1.5))
        self.add(self.disc(cx + 12, cy + 12, 5, fill="#25515e", stroke="#000000", sw=0))
        self.caption("Village well", cx - 50, cy + 48, 100)

    def market_stall_wreck(self, cx, cy):
        self.drop_shadow(cx - 64, cy - 34, 128, 68, off=5, alpha=0.38, rotation=11)
        self.add(self.rect(cx - 64, cy - 34, 128, 68, "#6b4423", stroke=INK, sw=2, rotation=11))
        self.add(self.line(cx - 52, cy - 20, cx + 52, cy + 18, TIMBER_DK, 4))
        self.add(self.line(cx - 48, cy + 12, cx + 46, cy - 16, TIMBER_DK, 3))
        stripes = [
            ([(cx - 56, cy - 34), (cx - 26, cy - 28), (cx - 36, cy + 28), (cx - 66, cy + 20)], CLOTH_RED),
            ([(cx - 26, cy - 28), (cx + 2, cy - 23), (cx - 8, cy + 32), (cx - 36, cy + 28)], "#dfd3b8"),
            ([(cx + 2, cy - 23), (cx + 30, cy - 18), (cx + 16, cy + 34), (cx - 8, cy + 32)], CLOTH_RED),
        ]
        for pts, col in stripes:
            self.add(self.polygon(pts, col, alpha=0.9, stroke="#24120e", sw=1.5))
        self.crate(cx - 110, cy + 4, 42, 38)
        self.sack(cx - 20, cy + 56, 14)
        self.sack(cx + 14, cy + 52, 12, "#9c8763")
        for ax, ay, col in ((cx + 46, cy + 36, "#c43c2b"), (cx + 58, cy + 44, "#d49b35"),
                            (cx + 38, cy + 48, "#c43c2b"), (cx + 66, cy + 32, "#6d8c3a"),
                            (cx - 56, cy + 44, "#c43c2b")):
            self.add(self.disc(ax, ay, 4.2, fill=col, stroke="#2a160e", sw=1))

    def corpse_cart(self, cx, cy):
        # Gouged mud skid-ruts showing the runaway corpse-cart crashing from the north road
        for off in (-18, 18):
            skid = self.smooth([(1235 + off, 520), (1395 + off, 650), (1505 + off, 835)], steps=6)
            for (x1, y1), (x2, y2) in zip(skid, skid[1:]):
                self.add(self.line(x1, y1, x2, y2, "#1f1b15", 5, 0.42))

        # Necrotic scorched crater & radiating emerald ground fissures
        self.add(self.polygon(self.blob(cx, cy + 4, 155, 102, 0.16), "#131712", alpha=0.72))
        self.add(self.polygon(self.blob(cx, cy + 4, 122, 80, 0.14), "#0b0d0b", alpha=0.68))
        for deg, length in ((18, 138), (68, 102), (128, 118), (172, 144),
                            (218, 126), (282, 98), (334, 132)):
            a = math.radians(deg)
            mx = cx + math.cos(a) * length * 0.52 + math.sin(a) * 10
            my = cy + math.sin(a) * length * 0.44 - math.cos(a) * 8
            ex = cx + math.cos(a + 0.14) * length
            ey = cy + math.sin(a + 0.14) * length * 0.72
            self.add(self.line(cx, cy, mx, my, GREEN, 3, 0.55))
            self.add(self.line(mx, my, ex, ey, GREEN, 1.8, 0.4))

        # Faint Shadowfen iron rune ring etched around the crash
        self.add(self.outline(cx - 88, cy - 58, 176, 116, "#3b7d59", 2, 0.45, ell=True))

        # Spilled shrouds, splintered black planks & bones around the cart
        for sx, sy, rot in ((cx - 118, cy - 32, -24), (cx + 108, cy + 36, 19),
                            (cx - 72, cy + 56, 34)):
            self.add(self.rect(sx, sy, 36, 8, "#1e1b22", stroke="#07070a", sw=1.5, rotation=rot))
        self.bone_pile(cx - 94, cy + 44, 15)
        self.bone_pile(cx + 88, cy - 46, 15)

        # Shattered black Shadowfen iron-bound corpse-cart
        self.add(self.ellipse(cx - 118, cy - 64, 244, 138, "#000000", stroke="#000000", sw=0, alpha=0.45))
        self.add(self.rect(cx - 102, cy - 45, 204, 90, "#1d1a21", stroke="#07070a", sw=3, rotation=8))
        self.add(self.rect(cx - 88, cy - 33, 176, 66, "#2c2731", stroke="#0e0d12", sw=2, alpha=0.9, rotation=8))
        for ox in (-66, -32, 4, 38, 70):
            self.add(self.line(cx + ox - 5, cy - 30, cx + ox + 8, cy + 32, IRON_DK, 3.5, 0.85))
            self.add(self.line(cx + ox - 6, cy - 30, cx + ox + 7, cy + 32, "#626873", 1, 0.45))
        self.add(self.line(cx - 102, cy - 18, cx - 148, cy - 36, "#231e26", 6))
        self.add(self.line(cx - 100, cy + 12, cx - 140, cy + 30, "#231e26", 5))
        for wx, wy_off, broken in ((cx - 104, 24, True), (cx + 98, 22, False),
                                   (cx - 86, -54, False), (cx + 94, -46, True)):
            self.add(self.ellipse(wx - 21, cy + wy_off - 10, 42, 22, "#241f24", stroke="#07070a", sw=3))
            self.add(self.outline(wx - 14, cy + wy_off - 6, 28, 14, "#5d6058", 1.5, 0.6, ell=True))
            if broken:
                self.add(self.line(wx - 10, cy + wy_off + 6, wx + 16, cy + wy_off + 28, "#241f24", 4))

        # Pulsing green necrotic aura & faceted Necrotic Shard crystal
        for r, alpha in ((124, 0.12), (82, 0.22), (48, 0.38)):
            self.add(self.ellipse(cx - r / 2, cy - r * 0.42, r, r * 0.84, GREEN,
                                  stroke="#000000", sw=0, alpha=alpha))
        shard = self.add(self.polygon([
            (cx, cy - 32), (cx + 18, cy - 6), (cx + 10, cy + 25),
            (cx - 11, cy + 20), (cx - 19, cy - 7)
        ], "#7affad", stroke="#165e39", sw=3))
        shard["flags"][SCOPE] = {"shard": True, "part": PART}
        self.add(self.polygon([(cx, cy - 30), (cx + 16, cy - 6), (cx + 2, cy + 4)],
                              GREEN_HI, alpha=0.65))
        self.add(self.line(cx, cy - 30, cx + 9, cy + 23, "#e4ffef", 2, 0.85))
        self.add(self.line(cx - 17, cy - 6, cx + 16, cy - 6, "#c2ffd9", 1.5, 0.7))
        for sx, sy in ((cx - 28, cy - 18), (cx + 30, cy - 14), (cx + 24, cy + 22), (cx - 26, cy + 20)):
            self.add(self.disc(sx, sy, 2.6, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.85))

        self.add_light(cx, cy, 38, 12, GREEN, anim="pulse", alpha=0.45, speed=2, intensity=2)
        self.caption("Shattered corpse-cart", cx - 114, cy + 78, 200, tc="#a6f7c2")
        self.hidden_note("NECROTIC SHARD (objective): at (1550,900) in the shattered Shadowfen corpse-cart.\n"
                         "AC 13, 15 HP; immune poison/psychic/necrotic; vulnerable radiant; resistant to nonmagical weapons.\n"
                         "Destroying it (0 HP), or consecrating it at the Dawn Chapel font (action, DC 13 Religion; "
                         "automatic if Sister Maren is free), collapses every zombie in Greymark at the end of the round.\n"
                         "Each round on a 1-2 on d6, one corpse within 60 ft rises as a Zombie (max 3 added).",
                         1270, 560, 560, 100, color="#a6f7c2",
                         flags={"shard": True, "part": PART})

    # -- village yards & outskirts decor ------------------------------------
    def churchyard(self):
        self.add(self.polygon(self.blob(195, 392, 82, 168, 0.08), "#22301e", alpha=0.6))
        self.dry_stone_wall([(268, 232), (126, 232), (126, 372)])
        self.dry_stone_wall([(126, 424), (126, 552), (268, 552)])
        for gx, gy in ((162, 268), (222, 268), (162, 345), (222, 345), (166, 475), (224, 475)):
            self.add(self.rect(gx - 12, gy + 8, 30, 38, "#2a271f", stroke="#000000", sw=0, alpha=0.45))
            self.drop_shadow(gx - 12, gy - 8, 24, 18, off=3, alpha=0.35)
            self.add(self.rect(gx - 12, gy - 8, 24, 16, STONE_HI, stroke=INK, sw=2))
            self.add(self.line(gx, gy - 5, gx, gy + 5, STONE_DK, 2, 0.7))
            self.add(self.line(gx - 4, gy - 1, gx + 4, gy - 1, STONE_DK, 2, 0.7))
        self.flower(184, 305, "#e8d99a")
        self.flower(206, 512, "#c9d8ff")

    def inn_garden_and_forge_yard(self):
        # Fenced cottage vegetable garden north-west of the Wayfarer Inn (x=108..295, y=616..718)
        self.post_fence([(108, 718), (108, 616), (296, 616), (296, 718)])
        self.add(self.rect(120, 628, 118, 78, "#2f2419", stroke=MUD_DK, sw=2))
        for ry in (642, 662, 682, 698):
            self.add(self.line(126, ry, 232, ry, "#1f170f", 3, 0.65))
            for cx in range(134, 230, 20):
                self.add(self.disc(cx, ry - 1, 5.5, fill="#4f7536" if (cx + ry) % 4 else "#6d9146",
                                   stroke="#223617", sw=1))
        self.barrel(264, 648, 26)
        self.barrel(266, 684, 26)

        # Fenced smithy coal & lumber yard west of Branik's Forge (x=96..238, y=1430..1670)
        self.post_fence([(238, 1430), (98, 1430), (98, 1668), (238, 1668)])
        for lx in range(114, 186, 18):
            self.add(self.rect(lx, 1450, 15, 54, TIMBER, stroke=INK, sw=1.5))
            self.add(self.line(lx + 4, 1454, lx + 4, 1500, TIMBER_LT, 1, 0.5))
        self.add(self.disc(142, 1565, 24, fill="#000000", stroke="#000000", sw=0, alpha=0.28))
        self.add(self.outline(120, 1543, 44, 44, TIMBER_DK, 4, 0.95, ell=True))
        self.add(self.outline(120, 1543, 44, 44, IRON, 1.5, 0.7, ell=True))
        for i in range(4):
            a = math.pi * i / 4
            self.add(self.line(142 - math.cos(a) * 20, 1565 - math.sin(a) * 20,
                               142 + math.cos(a) * 20, 1565 + math.sin(a) * 20, TIMBER, 2))
        self.crate(120, 1612, 38, 34)
        self.sack(184, 1626, 14, "#4f4b46")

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
    b.millrace_stream()

    # Branching lanes drawn FIRST, continuous main road SECOND, cobble square THIRD -> zero T-junction seams!
    main_road = [(1200, 1800), (1200, 1540), (1200, 1280), (1200, 950),
                 (1200, 620), (1200, 310), (1200, 0)]
    lane_chapel = [(1020, 760), (790, 705), (575, 655), (550, 608)]
    lane_inn = [(950, 1050), (820, 1050), (710, 1050)]
    lane_mill = [(1450, 760), (1532, 632), (1578, 536), (1692, 532)]
    lane_forge = [(1200, 1295), (940, 1335), (675, 1345), (550, 1390)]
    lane_hall_n = [(1455, 938), (1760, 942), (1895, 985), (1900, 1040)]
    lane_hall_w = [(1200, 1285), (1415, 1342), (1590, 1350)]

    b.clearing(1200, 950, 470, 350, base=MUD_LT, mid=MUD)
    for l_pts in (lane_chapel, lane_inn, lane_mill, lane_forge, lane_hall_n, lane_hall_w):
        b.path(l_pts, 46, color=MUD_LT, edge=MUD_DK, center=MUD)
    b.path(main_road, 96, color=MUD_LT, edge=MUD_DK, center=GRAVEL)

    b.millrace_bridge()
    b.cobble_square(920, 720, 1480, 1180)
    b.churchyard()
    b.inn_garden_and_forge_yard()

    # Pass 1: Building foundation shadows, thresholds, and distinct interior floors
    for spec in BUILDINGS:
        b.building_floor(spec)

    # --- 1. Dawn Chapel interior (rect: 300, 200, 800, 600) ---
    cp = BY_ID["chapel"]["rect"]
    # Two-stepped stone chancel dais, golden sun mosaic & royal-blue sanctuary runner
    b.add(b.rect(cp[0] + 42, cp[1] + 14, 416, 84, "#545560", stroke=INK, sw=2))
    b.add(b.rect(cp[0] + 62, cp[1] + 18, 376, 68, "#5e606b", stroke=STONE_DK, sw=1.5))
    b.add(b.line(cp[0] + 46, cp[1] + 96, cp[0] + 454, cp[1] + 96, STONE_HI, 2, 0.7))
    b.rug(512, 286, 76, 294, fill=CLOTH_BLUE, trim=GOLD)
    b.add(b.outline(520, 304, 60, 44, GOLD, 1.5, 0.55, ell=True))
    # Draped altar with golden sun-chalice, open scripture & candles
    b.wood_surface(490, 232, 120, 40, fill="#7c5c38", step=8)
    b.add(b.rect(514, 234, 72, 36, "#f2e8cf", stroke=GOLD, sw=1.5))
    b.add(b.rect(532, 242, 20, 16, "#3a4f7a", stroke=GOLD, sw=1))
    b.add(b.disc(566, 250, 5.5, fill=GOLD, stroke="#6e5110", sw=1))
    b.candle_dot(502, 250)
    b.candle_dot(598, 250)
    # Sun-crest stone relief & sanctuary banners on north wall
    b.add(b.disc(550, 214, 10, fill=GOLD, stroke="#6e5110", sw=1))
    b.wall_banner(418, 210, 28, 36, fill=CLOTH_BLUE, trim=GOLD)
    b.wall_banner(654, 210, 28, 36, fill=CLOTH_BLUE, trim=GOLD)
    # Carved wooden pews (3 rows flanking the aisle; leaves (480,480) & (620,480) clear)
    for py in (312, 360, 408):
        for px in (336, 654):
            b.wood_surface(px, py, 110, 24, fill="#634224", step=7)
            b.add(b.rect(px, py, 110, 6, TIMBER_DK, stroke=INK, sw=1))
    # Consecration font at (550, 405)
    fx, fy = 550, 405
    b.add(b.disc(fx + 4, fy + 5, 42, fill="#000000", stroke="#000000", sw=0, alpha=0.35))
    b.add(b.disc(fx, fy, 40, fill=STONE_HI, stroke=INK, sw=3))
    b.add(b.disc(fx, fy, 33, fill=STONE, stroke=STONE_DK, sw=2))
    b.add(b.disc(fx, fy, 26, fill="#357487", stroke="#bcebf2", sw=2, alpha=0.95))
    b.add(b.disc(fx, fy, 17, fill="#65b5c9", stroke="#000000", sw=0, alpha=0.65))
    b.add(b.outline(fx - 21, fy - 21, 42, 42, "#dffaff", 1.5, 0.65, ell=True))
    b.add(b.label("\u2727", fx - 20, fy - 20, 40, 40, fs=24, tc="#f5ffff"))
    b.add_light(fx, fy, 16, 6, "#8be8ff", anim="pulse", alpha=0.32, speed=2, intensity=2)
    b.caption("Consecration font", fx - 65, fy + 46, 130, tc="#c7e8ed")
    # Hasty barricade planks & dropped prayer book near south door
    b.add(b.rect(422, 562, 58, 12, TIMBER, stroke=INK, sw=1.5, rotation=-8))
    b.add(b.rect(622, 560, 56, 12, TIMBER, stroke=INK, sw=1.5, rotation=7))
    b.add(b.rect(476, 548, 16, 12, CLOTH_BLUE, stroke=GOLD, sw=1, rotation=18))
    for lx, ly in ((365, 265), (735, 265), (550, 560)):
        b.lamp(lx, ly, "#ffe0a0", 30, 10)

    # --- 2. The Wayfarer Inn interior (rect: 100, 800, 700, 1300) ---
    inn = BY_ID["inn"]["rect"]
    b.rug(375, 920, 150, 95, fill="#6b2722", trim=CLOTH_GOLD)
    b.rug(192, 992, 76, 68, fill="#4f3b28", trim="#9c8056", ell=True)
    # Bar counter, back-bar kegs, colorful bottle shelf (clear of Oil lamp caption!) & stools
    b.barrel(142, 822, 22)
    b.barrel(296, 822, 22)
    b.add(b.rect(236, 811, 44, 12, TIMBER_DK, stroke=INK, sw=1.5))
    for bx_b, bcol in ((243, "#3c8c5a"), (253, "#b84435"), (263, "#d49b38"), (272, "#4b79a8")):
        b.add(b.disc(bx_b, 817, 3, fill=bcol, stroke=INK, sw=1))
    b.wood_surface(126, 840, 206, 36, fill=TIMBER, step=8)
    b.add(b.rect(300, 816, 32, 26, TIMBER, stroke=INK, sw=2))
    b.mug(158, 856)
    b.mug(264, 854)
    for sx in (156, 206, 304):
        b.stool(sx, 888, 8)
    b.lamp(inn[0] + 110, inn[1] + 58, "#ffd08a", 18, 6)  # oil lamp on the bar (210, 858)
    b.caption("Oil lamp", 164, 814, 88, tc="#ffe4a8")
    # Stone hearth on west wall (light at 175, 1035)
    b.drop_shadow(108, 982, 76, 84, off=4, alpha=0.4)
    b.add(b.rect(108, 982, 76, 84, STONE_DK, stroke=INK, sw=2))
    b.add(b.rect(118, 994, 54, 60, "#1a0f0a", stroke="#000000", sw=0))
    b.add(b.line(126, 1006, 162, 1042, TIMBER_DK, 5))
    b.add(b.line(126, 1042, 162, 1006, TIMBER, 5))
    b.add(b.ellipse(128, 1008, 42, 36, "#ff5a1a", stroke="#000000", sw=0, alpha=0.9))
    b.add(b.ellipse(138, 1016, 24, 22, "#ffd27a", stroke="#000000", sw=0, alpha=0.95))
    b.lamp(inn[0] + 75, inn[1] + 235, "#ff9b40", 26, 9)
    # Tavern tables (keeping (260,900), (430,900), (340,980), (520,980) open!)
    for tx, ty in ((575, 875), (618, 988)):
        b.drop_shadow(tx - 32, ty - 22, 64, 44, ell=True, off=4)
        b.add(b.disc(tx, ty, 32, 22, fill="#634022", stroke=INK, sw=2))
        b.add(b.outline(tx - 26, ty - 16, 52, 32, TIMBER_LT, 1, 0.5, ell=True))
        b.plate(tx - 12, ty - 4)
        b.mug(tx + 10, ty + 5)
        b.candle_dot(tx + 2, ty - 6)
        b.stool(tx - 40, ty, 8)
        b.stool(tx + 40, ty, 8)
    # Overturned round table, spilled ale puddle, scattered cards & mugs from zombie attack
    b.add(b.polygon(b.blob(268, 1018, 22, 14, 0.2), "#8c6223", alpha=0.38))
    b.add(b.disc(230, 1012, 14, 28, fill="#4e3119", stroke=INK, sw=2, rotation=24))
    b.mug(262, 1018)
    b.mug(248, 968)
    b.paper_sheet(294, 1034, 10, 13, rot=22)
    b.paper_sheet(310, 1040, 10, 13, rot=-15)
    # Visible interior partition wall & stair door along y=1080
    b.interior_partition_visual(106, 694, 360, 460, 1080)
    # Upstairs stairs, landing runner, barricade crate, two beds, coiled escape rope & lamp
    b.staircase(126, 1094, 114, 184, treads=8)
    b.caption("Upstairs", 254, 1102, 88)
    b.crate(332, 1092, 28, 26)
    b.rug(430, 1148, 192, 114, fill="#35524a", trim=CLOTH_GOLD)
    b.bed(504, 1126, 124, 66, blanket="#82332e", pillow_side="w")
    b.wood_surface(504, 1198, 34, 30, fill="#5c3d22", step=8)
    b.lamp(520, 1200, "#ffd08a", 24, 8)
    b.bed(258, 1218, 112, 58, blanket=CLOTH_BLUE, pillow_side="w")
    b.chest_box(636, 1222, 44, 54)
    # Coiled 50-ft rope clue/prop beside the upstairs east escape window (700, 1185)
    b.add(b.disc(672, 1185, 11, fill="#9e8458", stroke="#4d3d22", sw=1.5))
    b.add(b.outline(665, 1178, 14, 14, "#cbb282", 1.5, 0.8, ell=True))

    # --- 3. Miller's Millhouse interior (rect: 1700, 250, 2300, 700) ---
    ml = BY_ID["mill"]["rect"]
    # Spilled flour dust patches on the lower stone grinding floor
    for fx, fy, rx, ry in ((1985, 365, 76, 58), (2135, 330, 46, 32), (1830, 320, 36, 26)):
        b.add(b.polygon(b.blob(fx, fy, rx, ry, 0.18), "#d8cfb8", alpha=0.25))
    # Heavy oak drive shaft, iron cogwheel & drive beam linking wheel (1640,460) -> lever (1800,460) -> millstone
    b.add(b.line(1802, 456, 1990, 348, TIMBER_DK, 8, 0.75))
    b.add(b.line(1802, 456, 1990, 348, IRON, 3, 0.65))
    b.add(b.rect(1640, 448, 152, 20, TIMBER_DK, stroke=INK, sw=2))
    b.add(b.line(1644, 454, 1788, 454, TIMBER_LT, 3, 0.6))
    # Iron gear wheel next to the lever box
    b.add(b.disc(1766, 458, 18, fill=IRON, stroke=INK, sw=2))
    b.add(b.disc(1766, 458, 8, fill=IRON_DK, stroke=INK, sw=1.5))
    # Mill wheel lever mechanism at (1800, 460)
    b.drop_shadow(1784, 438, 36, 36, off=3)
    b.add(b.rect(1784, 438, 36, 36, IRON_DK, stroke=INK, sw=2))
    b.add(b.rect(1790, 444, 24, 24, IRON, stroke=INK, sw=1))
    b.add(b.line(1802, 456, 1818, 432, TIMBER_LT, 5))
    b.add(b.disc(1818, 432, 5, fill="#c94a38", stroke=INK, sw=1.5))
    b.caption("Wheel lever", 1748, 474, 106, tc="#ffe0a0")
    # Carved Millstone & wooden hopper centered at (1990, 348)
    mx, my = 1990, 348
    b.add(b.disc(mx + 4, my + 5, 58, fill="#000000", stroke="#000000", sw=0, alpha=0.36))
    b.add(b.disc(mx, my, 56, fill=TIMBER_DK, stroke=INK, sw=3))
    b.add(b.disc(mx, my, 46, fill="#8a8277", stroke=INK, sw=2))
    for i in range(12):
        a = math.tau * i / 12
        b.add(b.line(mx + math.cos(a) * 16, my + math.sin(a) * 16,
                     mx + math.cos(a) * 44, my + math.sin(a) * 44, "#57524b", 1.5, 0.7))
    b.add(b.disc(mx, my, 18, fill="#4e4842", stroke=INK, sw=2))
    b.add(b.rect(mx - 14, my - 14, 28, 28, TIMBER, stroke=INK, sw=2))
    b.add(b.disc(mx, my, 7, fill="#d8c38a", stroke=TIMBER_DK, sw=1))
    # Grain bins & flour sacks along north and east walls
    for bx in (1740, 1810):
        b.wood_surface(bx, 266, 58, 38, fill="#6e4f2f", step=8)
        b.add(b.rect(bx + 5, 271, 48, 28, "#cbb47a", stroke="#7a683a", sw=1))
    for sx, sy, col in ((2175, 290, "#dfd6c3"), (2215, 296, "#d4cab4"),
                        (2248, 330, "#dfd6c3"), (2238, 435, "#c2b08b")):
        b.sack(sx, sy, 16, col)
    # Visible loft partition wall & door along y=500
    b.interior_partition_visual(1706, 2294, 1940, 2040, 500)
    # Raised timber loft (y=500..700): stairs, straw pile, loft rug, two cots, chest & sacks
    b.staircase(1736, 514, 114, 168, treads=8)
    b.add(b.polygon(b.blob(1902, 548, 36, 24, 0.2), STRAW, alpha=0.82, stroke="#7a6126", sw=1.5))
    b.rug(2055, 565, 195, 56, fill="#6e3a28", trim=CLOTH_GOLD)
    b.bed(2044, 632, 106, 52, blanket="#7a5432", pillow_side="w")
    b.bed(2172, 632, 106, 52, blanket="#465e3b", pillow_side="w")
    b.chest_box(1884, 634, 66, 44)
    b.sack(2236, 536, 16, "#cbb47a")
    b.sack(2262, 562, 15, "#dfd6c3")
    # Mill wheel outside west wall at (1640, 460) — sized r=48 so footbridge at y=508..558 clears cleanly!
    wx, wy = 1640, 460
    b.add(b.disc(wx + 4, wy + 5, 50, fill="#000000", stroke="#000000", sw=0, alpha=0.38))
    b.add(b.disc(wx, wy, 48, fill="#4a331c", stroke=INK, sw=3.5))
    b.add(b.disc(wx, wy, 36, fill=WATER_MID, stroke=INK, sw=2, alpha=0.85))
    for i in range(10):
        a = math.tau * i / 10
        b.add(b.line(wx + math.cos(a) * 12, wy + math.sin(a) * 12,
                     wx + math.cos(a) * 46, wy + math.sin(a) * 46, "#8c6239", 4.5, 0.95))
    b.add(b.outline(wx - 38, wy - 38, 76, 76, IRON, 2, 0.8, ell=True))
    b.add(b.disc(wx, wy, 12, fill=IRON_DK, stroke=INK, sw=2))
    b.add(b.disc(wx, wy, 5, fill=IRON, stroke=INK, sw=1))
    b.caption("Mill wheel", wx - 55, wy - 70, 110)
    b.lamp(1900, 420, "#ffd08a", 26, 9)
    b.lamp(2100, 600, "#ffd08a", 20, 6)

    # --- 4. Branik's Forge interior (rect: 250, 1400, 800, 1750) ---
    fg = BY_ID["forge"]["rect"]
    # Great brick & iron forge hearth (268..394, 1446..1554; light at 340, 1500)
    b.drop_shadow(268, 1446, 126, 108, off=5, alpha=0.45)
    b.add(b.rect(268, 1446, 126, 108, "#46413d", stroke=INK, sw=3))
    for bx in range(284, 390, 18):
        b.add(b.line(bx, 1449, bx, 1551, "#262321", 1.5, 0.6))
    b.add(b.rect(284, 1460, 96, 80, "#190e09", stroke=IRON_DK, sw=2))
    for rx, ry, rw, rh, col in (
        (332, 1500, 38, 29, "#d9380f"),
        (336, 1502, 28, 20, FIRE),
        (340, 1504, 15, 11, "#fff0a6"),
    ):
        b.add(b.disc(rx, ry, rw, rh, fill=col, stroke="#000000", sw=0, alpha=0.95))
    b.lamp(fg[0] + 90, fg[1] + 100, "#ff7a2a", 32, 12)
    b.caption("Hot forge", 302, 1558, 92, tc="#ffbe8a")
    # Leather-and-wood bellows (nozzle routed on left x=284 so caption is 100% clear!) & coal bin
    b.add(b.line(284, 1594, 284, 1552, IRON, 5))
    b.add(b.polygon([(346, 1604), (288, 1586), (278, 1602), (288, 1622), (346, 1618)],
                    "#734c2b", stroke=INK, sw=2))
    b.wood_surface(272, 1656, 84, 68, fill="#453322", step=9)
    b.add(b.rect(280, 1664, 68, 52, "#1b1a19", stroke="#000000", sw=1))
    for cx_c, cy_c in ((300, 1682), (324, 1688), (310, 1702), (334, 1704)):
        b.add(b.disc(cx_c, cy_c, 8, 6, fill="#2e2d2b", stroke="#0f0e0d", sw=1))
    # Stone work-pad, horned steel anvil on oak block (485, 1504) & red-hot iron bar
    ax, ay = 485, 1504
    b.add(b.disc(ax, ay + 4, 48, 36, fill="#433f3b", stroke=STONE_DK, sw=1.5, alpha=0.75))
    b.drop_shadow(ax - 26, ay - 20, 52, 40, ell=True, off=4)
    b.add(b.disc(ax, ay, 26, 20, fill="#5e3c1e", stroke=INK, sw=2))
    b.add(b.polygon([(ax - 24, ay), (ax - 10, ay - 8), (ax + 22, ay - 8),
                     (ax + 22, ay + 8), (ax - 10, ay + 8)],
                    IRON, stroke=IRON_DK, sw=2))
    b.add(b.line(ax - 8, ay - 4, ax + 18, ay - 4, STEEL, 2, 0.85))
    b.add(b.line(ax - 2, ay + 2, ax + 16, ay - 1, "#ff8830", 3, 0.95))
    # Grindstone wheel (404, 1696), smithy workbench, east weapon rack & quench trough
    b.wood_surface(382, 1682, 46, 28, fill=TIMBER_DK, step=8)
    b.add(b.rect(390, 1689, 30, 14, STONE_HI, stroke=INK, sw=1.5))
    b.wood_surface(632, 1424, 146, 48, fill="#5c3b1e", step=9)
    b.add(b.rect(654, 1440, 42, 7, STEEL, stroke=IRON_DK, sw=1, rotation=8))
    b.add(b.line(650, 1442, 650, 1450, GOLD, 2))
    b.add(b.line(718, 1436, 744, 1456, TIMBER_LT, 3))
    b.add(b.rect(738, 1450, 12, 8, IRON, stroke=IRON_DK, sw=1))
    b.wood_surface(748, 1502, 34, 120, fill=TIMBER_DK, step=12)
    for wy_r in (1522, 1550, 1578, 1604):
        b.add(b.line(754, wy_r, 776, wy_r, STEEL, 3))
        b.add(b.line(756, wy_r - 4, 756, wy_r + 4, GOLD, 2))
    b.drop_shadow(676, 1646, 94, 60, ell=True, off=4)
    b.add(b.ellipse(676, 1646, 94, 60, TIMBER_DK, stroke=INK, sw=2.5))
    b.add(b.ellipse(684, 1654, 78, 44, "#244854", stroke=IRON_DK, sw=1.5))
    b.add(b.outline(694, 1662, 54, 26, "#6bb2c4", 1.5, 0.45, ell=True))
    b.wood_surface(456, 1684, 126, 44, fill="#593a1e", step=8)
    for hx_s in (476, 502, 528):
        b.add(b.outline(hx_s, 1698, 14, 14, IRON, 2, 0.85, ell=True))
    b.barrel(616, 1702, 28)

    # --- 5. Mayor's Hall interior (rect: 1600, 1050, 2250, 1650) ---
    hl = BY_ID["hall"]["rect"]
    b.rug(1618, 1318, 160, 64, fill=CLOTH_RED, trim=GOLD)
    b.rug(1776, 1148, 280, 234, fill=CLOTH_RED, trim=GOLD)
    b.rug(1658, 1468, 136, 110, fill="#2e4259", trim=CLOTH_GOLD)
    # Civic banners on north wall
    b.wall_banner(2015, 1060, 32, 42, fill=CLOTH_RED, trim=GOLD)
    b.wall_banner(2135, 1060, 32, 42, fill=CLOTH_BLUE, trim=GOLD)
    # Stone manor hearth on east wall (2188..2236, 1168..1284)
    b.drop_shadow(2188, 1168, 48, 116, off=4, alpha=0.4)
    b.add(b.rect(2188, 1168, 48, 116, STONE, stroke=INK, sw=2))
    b.add(b.rect(2196, 1184, 34, 84, "#1a0f0a", stroke="#000000", sw=0))
    b.add(b.disc(2212, 1226, 13, 24, fill="#ff621a", stroke="#000000", sw=0, alpha=0.9))
    b.add(b.disc(2214, 1226, 7, 14, fill="#ffd984", stroke="#000000", sw=0, alpha=0.95))
    b.add_light(2208, 1226, 22, 8, "#ff9b40", anim="torch", alpha=0.34, speed=3, intensity=2)
    # Mayor's head council desk (1656..1836, 1094..1144) with high-back chair, map & ledger
    b.chair(1746, 1080, "s", cushion=CLOTH_RED)
    b.wood_surface(1656, 1096, 180, 48, fill="#5e3b1e", step=8)
    b.add(b.rect(1682, 1106, 36, 26, PAPER, stroke="#8f826a", sw=1, rotation=-5))
    b.add(b.disc(1708, 1122, 3.5, fill=CLOTH_RED, stroke="#000000", sw=0))
    b.add(b.rect(1742, 1106, 28, 22, "#2e4a6b", stroke="#172638", sw=1, rotation=6))
    b.candle_dot(1816, 1118)
    b.flower(1670, 1118)
    # Two council tables with chairs (one chair knocked aside + trail of dropped papers toward cellar!)
    for tx in (1724, 1956):
        b.wood_surface(tx, 1224, 126, 46, fill="#634021", step=8)
        b.plate(tx + 34, 1247)
        b.mug(tx + 56, 1242)
        b.candle_dot(tx + 92, 1247)
        b.chair(tx + 36, 1208, "s")
        b.chair(tx + 92, 1208, "s")
        b.chair(tx + 36, 1286, "n")
    b.add(b.rect(2038, 1282, 20, 20, "#754f2d", stroke=INK, sw=2, rotation=32))
    b.paper_sheet(2016, 1326, 16, 20, rot=19)
    b.paper_sheet(2042, 1368, 15, 19, rot=-24)
    # West wall bookcase, SW parlor table & two chairs, SE cellar pantry stores
    b.bookcase_unit(1614, 1162, 38, 120, back="w")
    b.wood_surface(1700, 1498, 56, 52, fill="#613f20", step=8)
    b.plate(1724, 1524, r=5)
    b.chair(1682, 1524, "e", cushion=CLOTH_BLUE)
    b.chair(1728, 1566, "n", cushion=CLOTH_BLUE)
    b.crate(2172, 1334, 46, 42)
    b.barrel(2196, 1404, 30)
    for sx, sy in ((1824, 1592), (1862, 1602), (2188, 1450), (2206, 1486)):
        b.sack(sx, sy, 16)
    # Cellar hatch at (1980, 1430), 120x90 — recessed stone curb, iron hinges & brass ring
    b.drop_shadow(1974, 1424, 132, 102, off=4, alpha=0.4)
    b.add(b.rect(1974, 1424, 132, 102, STONE_DK, stroke=INK, sw=2))
    b.add(b.rect(1980, 1430, 120, 90, "#382718", stroke=INK, sw=3))
    for hy in (1448, 1466, 1484, 1502):
        b.add(b.line(1985, hy, 2095, hy, "#6b4b2c", 2.5, 0.8))
    b.add(b.line(2040, 1433, 2040, 1517, INK, 2.5, 0.85))
    for hx in (1983, 2077):
        b.add(b.rect(hx, 1442, 20, 7, IRON, stroke=IRON_DK, sw=1))
        b.add(b.rect(hx, 1498, 20, 7, IRON, stroke=IRON_DK, sw=1))
    b.add(b.outline(2031, 1467, 18, 18, GOLD, 3, 0.95, ell=True))
    b.caption("Cellar hatch", 1970, 1534, 140, tc="#ffd27f")
    b.lamp(1900, 1120, "#ffd08a", 30, 10)
    b.lamp(1750, 1500, "#ffd08a", 22, 7)

    # Pass 2: Crisp building walls, corner quoins, windows, chimneys & roof eaves
    # (Preserves exact wall generation order for all 5 buildings + interior partitions!)
    for spec in BUILDINGS:
        b.building_shell(spec)

    # Interior partition Wall documents (exact baseline coordinates & flags)
    b.wall(inn[0] + 20, 1080, inn[0] + 260, 1080, flags={SCOPE: {"building": "inn", "part": PART}})
    b.wall(inn[0] + 360, 1080, inn[2] - 20, 1080, flags={SCOPE: {"building": "inn", "part": PART}})
    b.wall(inn[0] + 260, 1080, inn[0] + 360, 1080, door=1, ds=0,
           flags={SCOPE: {"building": "inn", "villageDoor": True, "part": PART}})

    b.wall(ml[0] + 20, 500, ml[0] + 240, 500, flags={SCOPE: {"building": "mill", "part": PART}})
    b.wall(ml[0] + 340, 500, ml[2] - 20, 500, flags={SCOPE: {"building": "mill", "part": PART}})
    b.wall(ml[0] + 240, 500, ml[0] + 340, 500, door=1, ds=0,
           flags={SCOPE: {"building": "mill", "villageDoor": True, "part": PART}})

    # Building hidden GM notes (exact baseline coordinates, text & flags)
    b.hidden_note("DAWN CHAPEL: Sister Maren (Acolyte ally, use Sister Maren stat block) + 2 villagers at (480,480) and (620,480).\n"
                  "SAFE RALLY POINT: bring rescued villagers here or off the south road. Font at (550,405) consecrates the shard "
                  "(DC 13 Religion, or Maren does it for free). Maren can stabilize one downed villager/PC once and casts cure wounds 1/day.\n"
                  "2 ZOMBIES at (650,680) and (760,700) batter the south door (500,600)-(600,600). Hold or clear them by round 4, "
                  "or the door gives way; by round 6 Maren is endangered.",
                  300, 640, 520, 92, color="#c7e8ed", flags={"building": "chapel", "part": PART})
    b.hidden_note("THE WAYFARER INN: Innkeeper Dalla (430,900), 1 traveler (340,980), 1 child (450,1200 upstairs).\n"
                  "2 ZOMBIES in the common room (260,900) and (520,980); 1 more arrives at the stairs (720,1180) on round 3.\n"
                  "Oil lamp on the bar: an action to dash it into a 5-ft square deals 1d6 fire (zombies catch fire; fire suppresses any "
                  "special regeneration). Barricading the stair door (360,1080)-(460,1080) takes DC 12 Athletics and buys 2 rounds.\n"
                  "The upstairs window (east wall, y\u22481075) can be used as an escape route with a 50-ft rope.",
                  130, 1320, 540, 100, color="#ffe0a0", flags={"building": "inn", "part": PART})
    b.hidden_note("MILLER'S MILLHOUSE: Miller Tomas (1900,400), daughter Lysa (2100,600 loft), farmhand Joren (2200,600 loft).\n"
                  "2 ZOMBIES below (1850,380) and (2080,400). Mill wheel lever at (1800,460): a bonus action turns the wheel; "
                  "a creature in the wheel space (1640,460) or adjacent millrace makes a DC 13 Strength save or takes 1d10 bludgeoning "
                  "and falls prone/restrained. Starting the wheel is loud: 1 roaming Zombie investigates on round 2.\n"
                  "The millrace is 10 ft deep; a failed DC 13 Acrobatics check while crossing causes 1d6 bludgeoning.",
                  1710, 720, 560, 100, color="#ffe0a0", flags={"building": "mill", "part": PART})
    b.hidden_note("BRANIK'S FORGE: Branik (380,1550) and apprentice Pell (650,1600). 2 ZOMBIES outside the north door at "
                  "(620,1350) and (760,1380).\n"
                  "HOT FORGE at (390,1550): shove or push a creature into the coals (DC 13 Dexterity save, 2d6 fire damage on failure, "
                  "or 1d6 on success). Branik can hand a PC a hammer or spare blade if freed. If Branik fights, use the Greymark Villager "
                  "stat block with a +3 hammer (1d6+1 bludgeoning).",
                  250, 1770, 560, 100, color="#ffbe8a", flags={"building": "forge", "part": PART})
    b.hidden_note("MAYOR'S HALL: Mayor Hesta (2050,1500) + 2 villagers (1950,1550) and (2150,1550) hiding in the cellar.\n"
                  "DC 10 Perception spots the cellar hatch (1980,1430)-(2100,1520); it holds until round 6, when the "
                  "Corpse-Cart Husk or a Zombie breaks it open unless the party has cleared the hall.\n"
                  "The Husk and its 2 Zombie guards are outside near the corpse-cart (1550,900); see the Shard note.",
                  1610, 1670, 600, 92, color="#ffd27f", flags={"building": "hall", "part": PART})

    # --- Village square & exterior siege props ---
    b.well(1040, 860)
    b.market_stall_wreck(980, 1118)
    b.barrel(1335, 1110, 30)
    b.crate(1360, 1126, 36, 34)
    # Spilled hay under the north wrecked village cart
    b.add(b.polygon(b.blob(1292, 706, 26, 18, 0.2), STRAW, alpha=0.78, stroke="#7a6126", sw=1))
    b.cart_wreck(1350, 690)
    # Overturned barrel by Branik's Forge threshold & zombie drag-marks across the mud
    b.barrel(496, 1368, 24)
    b.pawprints([(1455, 885), (1385, 872), (1315, 888), (1250, 912)], color="#221e18", alpha=0.4)
    b.pawprints([(1480, 960), (1410, 995), (1330, 1020)], color="#221e18", alpha=0.38)
    b.pawprints([(715, 695), (655, 670), (595, 642)], color="#221e18", alpha=0.36)
    # Corpse-cart and Necrotic Shard
    b.corpse_cart(1550, 900)
    # Wrought-iron lampposts along the road
    for lx, ly in ((1110, 1290), (1290, 1290), (1110, 620), (1290, 620)):
        b.lamp(lx, ly, "#ffb86b", 28, 9, post=True)

    # --- Outskirts: boundary walls, roadside fences, woodland border & scatter ---
    gaps = {"south": [(1100, 1300)], "north": [(1100, 1300)]}
    b.boundary_walls(gaps)

    for fpts in (
        [(830, 1735), (1050, 1735)],
        [(1350, 1735), (1540, 1735)],
        [(820, 74), (1040, 74)],
        [(1360, 74), (1560, 74)],
        [(2285, 920), (2385, 920)],
    ):
        b.post_fence(fpts, post_step=58)

    # Exact 8 colliding dead trees (preserves all 32 tree wall segments 100%)
    for tx, ty, tr in ((120, 160, 46), (2150, 100, 44), (130, 1720, 42), (2320, 1760, 48),
                       (950, 260, 36), (1480, 220, 34), (1450, 1520, 32), (950, 1580, 30)):
        b.tree(tx, ty, tr, collide=True, kind="dead", tone=(tx + ty) % 4)

    # Decorative woodland fringe around village perimeter (non-colliding)
    perimeter_trees = [
        (48, 56, 38, "pine", 1), (215, 62, 36, "oak", 3), (440, 54, 34, "pine", 0),
        (680, 58, 38, "oak", 2), (875, 42, 30, "dead", 1), (1535, 42, 32, "dead", 2),
        (1785, 58, 36, "pine", 0), (1975, 62, 38, "oak", 3), (2335, 64, 40, "pine", 1),
        (2355, 220, 34, "oak", 2), (2358, 430, 32, "birch", 0), (2355, 640, 34, "pine", 1),
        (2348, 1005, 36, "oak", 3), (2352, 1240, 38, "pine", 0), (2350, 1490, 36, "oak", 1),
        (44, 360, 34, "oak", 2), (42, 580, 34, "pine", 1), (40, 1365, 34, "birch", 0),
        (44, 1560, 36, "oak", 3), (860, 1762, 34, "oak", 1), (1540, 1762, 36, "oak", 2),
        (1045, 465, 30, "birch", 0), (1380, 440, 32, "oak", 3),
        (1035, 1465, 30, "oak", 2), (1495, 1685, 32, "pine", 1),
    ]
    for tx, ty, tr, kind, tone in perimeter_trees:
        b.tree(tx, ty, tr, collide=False, kind=kind, tone=tone, simple=True)

    for rx, ry, rr in ((865, 168, 18), (1525, 176, 16), (885, 1665, 18),
                       (2315, 965, 19), (74, 748, 15)):
        b.rock(rx, ry, rr, int(rx + ry) % 3, collide=False)

    # Bushes placed clear of every building plaque
    for bx, by, br in ((338, 692, 17), (855, 635, 17), (1455, 625, 18), (1740, 845, 16),
                       (895, 1265, 19), (1455, 1240, 18), (850, 1700, 16), (1535, 1700, 18),
                       (875, 420, 17), (1540, 370, 16), (2295, 1685, 18)):
        b.bush(bx, by, br, (bx + by) % 4)

    all_roads = [main_road, lane_chapel, lane_inn, lane_mill,
                 lane_forge, lane_hall_n, lane_hall_w]
    b.scatter_tufts((45, 45, 2355, 1755), 80,
                    paths=all_roads, path_clear=56,
                    avoid=[(275, 135, 550, 490), (80, 735, 645, 590), (1675, 185, 650, 540),
                           (225, 1335, 600, 440), (1575, 985, 700, 690), (895, 695, 610, 510),
                           (105, 220, 175, 515), (90, 1420, 160, 260), (1585, 0, 110, 630),
                           (1640, 710, 760, 140)])

    # Subtle low-hanging dawn smoke wisps drifting from chimneys & the square
    for sx, sy, rx, ry in ((95, 965, 95, 36), (105, 1435, 105, 40),
                           (2260, 1160, 90, 34), (1490, 815, 130, 48)):
        b.add(b.polygon(b.blob(sx, sy, rx, ry, 0.22), "#d8d4c8", alpha=0.07))

    # Building plaques drawn above all vegetation so they are always crisp and legible
    for spec in BUILDINGS:
        px, py, pw = spec["plaque"]
        b.add(b.plaque(spec["name"], px, py, pw, 34, fs=20))

    # Labels, signpost & title plaque (centered cleanly on the roads)
    b.signpost(1335, 1615, ["Wayfarer's Road " + AR + " Warden's Gate",
                            "Shadowfen Road " + AR + " North"], w=270)
    b.add(b.label(AR + " Wayfarer's Road " + EM + " Warden's Gate", 990, 1746, 420, 24,
                  fs=13, tc="#e8dcc0"))
    b.add(b.label(AR + " Shadowfen Road", 1060, 24, 280, 24, fs=13, tc="#e8dcc0"))
    b.add(b.plaque(f"Greymark {EM} Under Siege", 930, 68, 540, 42, fs=24))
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
