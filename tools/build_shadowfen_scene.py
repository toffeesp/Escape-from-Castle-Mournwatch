"""Builds the Part 4 scene JSON: scenes/shadowfen-sanctum.json.

Part 4 is the finale boss battle. After Greymark the north road reaches
Shadowfen, where the party confronts their patron, the Grand Wizard of
Shadowfen, in the main hall of his sanctum.

  Shadowfen \u2014 The Grand Wizard's Sanctum (one big battle map, the Wizard's
  main room):
    \u2022 South double doors, carriage carpet running to the north dais.
    \u2022 Six obsidian pillars, two hooded guardian statues.
    \u2022 Central ritual circle (1250,1100) with four acolyte rune circles at
      (1000,850), (1500,850), (1000,1350), (1500,1350).
    \u2022 Four crypt niches on the side walls: (350,750), (2150,750),
      (350,1350), (2150,1350).
    \u2022 Tiered dais (tiers ending y=650 / 610 / 570), Shadow Throne at
      (1250,332); the Grand Wizard starts at (1250,470).
    \u2022 Stained-glass "Eye of Shadowfen" window on the north wall.
    \u2022 West study (Shadowfen tomes, reading desk), east alchemy lab
      (potions of transformation, tribute chest), embalming slab (west aisle),
      shadow mirror (east aisle).

Run from the project folder:

    python tools/build_shadowfen_scene.py

Reuses SceneBuilder from tools/build_forest_scenes.py and the furniture
helpers of VillageBuilder from tools/build_greymark_scene.py. Scene flags live
under "escape-from-castle-mournwatch"; "shadowfen" holds the boss battle data
read by the Shadowfen Boss Battle macro.
"""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import build_forest_scenes as F  # noqa: E402
import build_greymark_scene as G  # noqa: E402

SCOPE = F.SCOPE
PART = 4
OUT = ROOT / "scenes"
EM = "\u2014"
AR = "\u2192"

SCENE_NAME = f"Shadowfen {EM} The Grand Wizard's Sanctum"
SCENE_FILE = "shadowfen-sanctum.json"

# Hall geometry (wall centrelines; grid centres are 50 + 100k).
HALL = (100, 100, 2400, 1900)
DOOR = (1150, 1900, 1350, 1900)
DAIS_TIERS = [
    (850, 410, 800, 240, "#1b1e2a", "#333a4f", 2),
    (950, 350, 600, 260, "#20242f", "#3c4359", 2),
    (1050, 280, 400, 290, "#262b39", "#485069", 2),
]
THRONE = (1250, 332)
BOSS_SPOT = (1250, 470)
CIRCLE = (1250, 1100, 360)
STATIONS = [(1000, 850), (1500, 850), (1000, 1350), (1500, 1350)]
PILLARS = [(650, 650), (650, 1050), (650, 1450), (1850, 650), (1850, 1050), (1850, 1450)]
STATUES = [(950, 1790), (1550, 1790)]
CRYPTS = [(230, 750, "w"), (230, 1350, "w"), (2270, 750, "e"), (2270, 1350, "e")]
CRYPT_SPOTS = [(350, 750), (2150, 750), (350, 1350), (2150, 1350)]
DESK = (480, 430)
ALCHEMY = (2020, 430)
CHEST = (2220, 300)
MIRROR = (2262, 1080)
SLAB = (228, 1080)
ZOMBIE_STARTS = [(350, 750), (2150, 750), (650, 1650), (1850, 1650)]

# Palette (obsidian, emerald ritual light, royal purple, candle-warm studies).
INK = "#06070a"
VOID = "#06080c"
OBSIDIAN = "#151821"
OBSIDIAN_DK = "#0d0f15"
OBSIDIAN_HI = "#2a3040"
SLATE = "#232836"
SLATE_DK = "#171a24"
SLATE_HI = "#49526a"
IRON = "#3c424f"
IRON_DK = "#1b1e26"
STEEL = "#b3bcc8"
PURPLE_DK = "#1c1329"
PURPLE = "#2f2147"
PURPLE_HI = "#5a3f86"
GOLD = "#c9a24a"
GOLD_HI = "#f0d68a"
GOLD_DK = "#7a5d20"
GREEN = "#5fd68a"
GREEN_HI = "#b9ffd6"
GREEN_MID = "#2fa56a"
GREEN_DK = "#123a2a"
EMERALD = "#3fe0a0"
TEAL = "#2c7c74"
GLASS = "#1f7d5c"
BONE = "#d8d0bd"
BONE_DK = "#8f8877"
STONE = "#4b4a56"
STONE_DK = "#26252e"
STONE_HI = "#8c8a9c"
PAPER = "#e2d7b6"
PAPER_DK = "#b9ab84"
TEXT = "#f3ecd8"
TITLE = "#ecd9a0"


def octagon(cx, cy, r, rot=math.pi / 8):
    return [(cx + math.cos(rot + math.tau * i / 8) * r,
             cy + math.sin(rot + math.tau * i / 8) * r) for i in range(8)]


class SanctumBuilder(G.VillageBuilder):
    def __init__(self, seed=401, width=2500, height=2000, nav_order=30):
        F.SceneBuilder.__init__(self, seed, "hunters-gate", width, height, nav_order)
        self.name = SCENE_NAME
        self.environment = F.env(0.72, 0.22, "#7fd8c8", moon_hue=0.43)
        self.initial = {"x": 0, "y": 240, "scale": 0.46}
        self.backgroundColor = "#05070a"

    # gm_note uses the forest module's PART constant, so retag its output here.
    def gm_note(self, note):
        d = super().gm_note(note)
        d["flags"][SCOPE]["part"] = PART
        return d

    def hidden_note(self, text, x, y, w, h, color="#ff9a9a", flags=None, fs=12):
        d = F.SceneBuilder.hidden_note(self, text, x, y, w, h, color=color, flags=flags, fs=fs)
        d["flags"][SCOPE]["part"] = PART
        return d

    # -- walls documents -----------------------------------------------------
    def perimeter_walls(self):
        x1, y1, x2, y2 = HALL
        dx1, dy1, dx2, dy2 = DOOR
        flags = {SCOPE: {"part": PART, "sanctumWall": True}}
        self.wall(x1, y1, x2, y1, flags=flags)
        self.wall(x1, y1, x1, y2, flags=flags)
        self.wall(x2, y1, x2, y2, flags=flags)
        self.wall(x1, y2, dx1, y2, flags=flags)
        self.wall(dx2, y2, x2, y2, flags=flags)
        leaf = {SCOPE: {"part": PART, "grandDoor": True}}
        mid = (dx1 + dx2) / 2
        self.wall(dx1, dy1, mid, dy2, door=1, ds=0, flags=leaf)
        self.wall(mid, dy1, dx2, dy2, door=1, ds=0, flags=leaf)

    def pillar_walls(self, cx, cy, half=34):
        flags = {SCOPE: {"part": PART, "pillar": True}}
        self.wall(cx - half, cy - half, cx + half, cy - half, flags=flags)
        self.wall(cx + half, cy - half, cx + half, cy + half, flags=flags)
        self.wall(cx + half, cy + half, cx - half, cy + half, flags=flags)
        self.wall(cx - half, cy + half, cx - half, cy - half, flags=flags)

    def statue_walls(self, cx, cy, half=32):
        flags = {SCOPE: {"part": PART, "statue": True}}
        self.wall(cx - half, cy - half, cx + half, cy - half, flags=flags)
        self.wall(cx + half, cy - half, cx + half, cy + half, flags=flags)
        self.wall(cx + half, cy + half, cx - half, cy + half, flags=flags)
        self.wall(cx - half, cy + half, cx - half, cy - half, flags=flags)

    # -- terrain & floor -------------------------------------------------------
    def abyss_margin(self):
        self.add(self.rect(0, 0, self.width, self.height, VOID, stroke="#000000", sw=0))
        v = self.vis
        for _ in range(26):
            edge = v.choice(("n", "s", "w", "e"))
            if edge == "n":
                cx, cy = v.uniform(60, self.width - 60), v.uniform(6, 74)
                rx, ry = v.uniform(90, 260), v.uniform(22, 46)
            elif edge == "s":
                cx, cy = v.uniform(60, self.width - 60), v.uniform(1926, 1994)
                rx, ry = v.uniform(90, 260), v.uniform(22, 44)
            elif edge == "w":
                cx, cy = v.uniform(8, 72), v.uniform(120, self.height - 120)
                rx, ry = v.uniform(26, 50), v.uniform(80, 220)
            else:
                cx, cy = v.uniform(self.width - 72, self.width - 8), v.uniform(120, self.height - 120)
                rx, ry = v.uniform(26, 50), v.uniform(80, 220)
            col = v.choice(("#1a1230", "#0d2430", "#221430", "#0b1a22"))
            self.add(self.polygon(self.blob(cx, cy, rx, ry, 0.24), col, alpha=v.uniform(0.3, 0.55)))
            if v.random() < 0.45:
                self.add(self.polygon(self.blob(cx + rx * 0.2, cy, rx * 0.55, ry * 0.6, 0.3),
                                      "#0f3a33", alpha=0.28))
        # emerald fissures leaking out from beneath the sanctum walls
        for (fx, fy, ang, ln) in ((70, 380, 2.9, 70), (60, 1220, 2.6, 55), (2440, 520, 0.2, 62),
                                  (2436, 1480, 0.5, 50), (520, 66, -1.4, 55), (1980, 68, -1.7, 48),
                                  (700, 1942, 1.5, 46), (1810, 1940, 1.7, 52)):
            pts = [(fx, fy)]
            a = ang
            for _ in range(3):
                a += v.uniform(-0.5, 0.5)
                pts.append((pts[-1][0] + math.cos(a) * ln / 3, pts[-1][1] + math.sin(a) * ln / 3))
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                self.add(self.line(ax, ay, bx, by, "#1f8a68", 3.2, 0.42))
                self.add(self.line(ax, ay, bx, by, "#7dffc4", 1.2, 0.5))
        # faint outer glow hugging the sanctum footprint
        self.add(self.outline(72, 72, 2356, 1856, "#231a44", 4, 0.5))

    def floor(self):
        x1, y1, x2, y2 = HALL[0] + 23, HALL[1] + 23, HALL[2] - 23, HALL[3] - 23
        w, h = x2 - x1, y2 - y1
        self.add(self.rect(x1, y1, w, h, OBSIDIAN, stroke=INK, sw=0))
        tones = ("#14171f", "#171a23", "#12151c", "#191c26", "#151821", "#101319")
        v = self.vis
        for row, ty in enumerate(range(123, 1877, 100)):
            for col, tx in enumerate(range(123, 2377, 100)):
                tw, th = min(100, 2377 - tx), min(100, 1877 - ty)
                colr = tones[(row * 3 + col * 5 + (row * col) % 4) % len(tones)]
                self.add(self.rect(tx + 2, ty + 2, tw - 3, th - 3, colr, stroke="#0a0c11", sw=1, alpha=0.94))
                # polished sheen streaks on some slabs
                if (row * 7 + col * 3) % 5 == 0:
                    self.add(self.line(tx + 16, ty + 20, tx + 44, ty + 12, "#2b3245", 1.6, 0.38))
                    self.add(self.line(tx + 30, ty + 34, tx + 62, ty + 24, "#232a3c", 1.2, 0.3))
                # inlaid emerald rune tile grid points on the aisle lines
                if (row in (4, 12) and col % 4 == 2) and 2 < col < 21:
                    cx, cy = tx + 50, ty + 50
                    self.add(self.polygon([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)],
                                          "#0f342b", alpha=0.8, stroke=GREEN_MID, sw=1.5))
                    self.add(self.disc(cx, cy, 3.4, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.85))
        # grout lines
        for gx in range(223, 2377, 100):
            self.add(self.line(gx, 123, gx, 1877, "#07090d", 2, 0.55))
        for gy in range(223, 1877, 100):
            self.add(self.line(123, gy, 2377, gy, "#07090d", 2, 0.55))
        # obsidian veins and faint purple/teal sheen cracks
        for _ in range(34):
            vx, vy = v.uniform(180, 2320), v.uniform(160, 1840)
            ang = v.uniform(0, math.tau)
            pts = [(vx, vy)]
            for _k in range(v.randint(2, 4)):
                ang += v.uniform(-0.7, 0.7)
                ln = v.uniform(26, 80)
                pts.append((pts[-1][0] + math.cos(ang) * ln, pts[-1][1] + math.sin(ang) * ln))
            col = v.choice(("#2b2340", "#1f3540", "#243247", "#302348"))
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                self.add(self.line(ax, ay, bx, by, col, 1.8, 0.38))
        # interior ambient shadow hugging the walls
        for ox, oy, ow, oh in ((123, 123, 2254, 16), (123, 1861, 2254, 16),
                               (123, 123, 16, 1754), (2361, 123, 16, 1754)):
            self.add(self.rect(ox, oy, ow, oh, "#000000", stroke="#000000", sw=0, alpha=0.3))

    def perimeter_wall_visual(self):
        x1, y1, x2, y2 = HALL
        dx1, dy1, dx2, dy2 = DOOR
        segs = [
            (x1, y1, x2, y1, "h"), (x1, y1, x1, y2, "v"), (x2, y1, x2, y2, "v"),
            (x1, y2, dx1, y2, "h"), (dx2, y2, x2, y2, "h"),
        ]
        for ax, ay, bx, by, ori in segs:
            self.add(self.line(ax, ay, bx, by, "#000000", 72, 0.55))
            self.add(self.line(ax, ay, bx, by, "#0d1017", 54, 1.0))
            self.add(self.line(ax, ay, bx, by, "#181c27", 42, 1.0))
            self.add(self.line(ax, ay, bx, by, "#222839", 14, 0.55))
            if ori == "h":
                sgy = 1 if ay < 1000 else -1
                self.add(self.line(ax + 12, ay + sgy * 16, bx - 12, by + sgy * 16, "#3f475e", 2.5, 0.7))
                self.add(self.line(ax + 12, ay - sgy * 20, bx - 12, by - sgy * 20, "#3d2b63", 3, 0.7))
                for px in range(int(ax) + 60, int(bx) - 20, 80):
                    self.add(self.line(px, ay - 21, px, ay + 21, "#07090d", 2, 0.6))
            else:
                sgx = 1 if ax < 1250 else -1
                self.add(self.line(ax + sgx * 16, ay + 12, bx + sgx * 16, by - 12, "#3f475e", 2.5, 0.7))
                self.add(self.line(ax - sgx * 20, ay + 12, bx - sgx * 20, by - 12, "#3d2b63", 3, 0.7))
                for py in range(int(ay) + 60, int(by) - 20, 80):
                    self.add(self.line(ax - 21, py, ax + 21, py, "#07090d", 2, 0.6))

    def rug_runner(self):
        x, y, w, h = 1176, 700, 148, 1154
        self.add(self.rect(x + 5, y + 6, w, h, "#000000", stroke="#000000", sw=0, alpha=0.36))
        self.add(self.rect(x, y, w, h, "#2c1b3e", stroke="#120b1a", sw=2.5, alpha=0.97))
        self.add(self.outline(x + 7, y + 7, w - 14, h - 14, GOLD, 2.2, 0.8))
        self.add(self.outline(x + 14, y + 14, w - 28, h - 28, "#6b4b9a", 2, 0.75))
        for cy in range(y + 42, y + h - 26, 72):
            cx = x + w / 2
            self.add(self.polygon([(cx, cy - 21), (cx + 27, cy), (cx, cy + 21), (cx - 27, cy)],
                                  "#3a2556", stroke=GOLD, sw=1.6, alpha=0.96))
            self.add(self.polygon([(cx, cy - 10), (cx + 13, cy), (cx, cy + 10), (cx - 13, cy)],
                                  "#241534", stroke="#6b4b9a", sw=1, alpha=0.9))
            self.add(self.disc(cx, cy, 4.6, fill=EMERALD, stroke="#0d3b26", sw=1))
        for fx in range(int(x + 6), int(x + w - 3), 10):
            self.add(self.line(fx, y - 6, fx, y + 1, "#d9c693", 1.5, 0.8))
            self.add(self.line(fx, y + h - 1, fx, y + h + 6, "#d9c693", 1.5, 0.8))

    def lancet(self, x, y, w, h, tip=30, base="#0f141d"):
        cx = x + w / 2
        pts = [(x, y + h), (x, y + tip + 8), (cx, y), (x + w, y + tip + 8), (x + w, y + h)]
        self.add(self.polygon(pts, base, stroke="#05070b", sw=3))
        inset = 7
        ix, iy, iw = x + inset, y + inset + 6, w - 2 * inset
        inner = [(ix, iy + h - 2 * inset), (ix, iy + tip), (cx, iy + 2), (ix + iw, iy + tip), (ix + iw, iy + h - 2 * inset)]
        glass = ("#1f8a64", "#27a37a", "#17624f", "#33b98a", "#124a45", "#2c8f80")
        self.add(self.polygon(inner, "#12483e", stroke="#06110f", sw=2))
        rows = 5
        pane_h = (h - 2 * inset - 10) / rows
        for r in range(rows):
            py = iy + 8 + r * pane_h
            cols = 2 if w < 120 else 3
            for c in range(cols):
                px = ix + 3 + c * (iw - 6) / cols
                pw = (iw - 6) / cols
                col = glass[(r * 3 + c * 2 + int(x)) % len(glass)]
                self.add(self.rect(px, py, pw - 2, pane_h - 2, col, stroke="#04100e", sw=1.2, alpha=0.92))
                if (r + c) % 2 == 0:
                    self.add(self.line(px + 3, py + pane_h - 4, px + pw - 5, py + 3, "#c8ffe4", 1.2, 0.45))
        # pointed tracery at the tip
        self.add(self.line(cx, iy + 2, cx, iy + tip + 4, "#05070b", 3))
        self.add(self.line(ix, iy + tip, cx, iy + 2, "#2f6f61", 1.6, 0.8))
        self.add(self.line(ix + iw, iy + tip, cx, iy + 2, "#2f6f61", 1.6, 0.8))

    def north_window(self):
        self.add(self.ellipse(1030, 96, 440, 170, "#000000", stroke="#000000", sw=0, alpha=0.35))
        self.add(self.rect(1020, 86, 460, 164, "#0c0f16", stroke="#040507", sw=3))
        self.add(self.rect(1030, 94, 440, 148, "#1a1e29", stroke="#2c3245", sw=2))
        self.add(self.outline(1036, 100, 428, 136, "#3f475e", 1.5, 0.55))
        self.lancet(1044, 104, 92, 128, tip=26)
        self.lancet(1356, 104, 92, 128, tip=26)
        self.lancet(1146, 104, 208, 128, tip=34)
        # Eye of Shadowfen rose window in the centre lancet
        cx, cy = 1250, 176
        self.add(self.disc(cx, cy, 62, fill="#0a1f1c", stroke="#050a0a", sw=3))
        self.add(self.disc(cx, cy, 55, fill="#17624f", stroke=GOLD, sw=3))
        for i in range(12):
            a = math.tau * i / 12
            self.add(self.line(cx + math.cos(a) * 30, cy + math.sin(a) * 30,
                               cx + math.cos(a) * 52, cy + math.sin(a) * 52, "#07110f", 2.5, 0.9))
            self.add(self.disc(cx + math.cos(a) * 42, cy + math.sin(a) * 42, 5.4,
                               fill=("#3fe0a0" if i % 2 == 0 else "#b9ffd6"), stroke="#06110f", sw=1.2, alpha=0.95))
        self.add(self.ellipse(cx - 36, cy - 22, 72, 44, "#8fffd0", stroke="#0a1f1c", sw=3))
        self.add(self.ellipse(cx - 30, cy - 16, 60, 32, "#d9fff0", stroke="#0a1f1c", sw=2, alpha=0.95))
        self.add(self.disc(cx, cy, 17, fill="#0b2f27", stroke="#04100e", sw=2))
        self.add(self.disc(cx, cy, 7.5, fill="#061713", stroke="#000000", sw=0))
        self.add(self.disc(cx - 3, cy - 4, 2.4, fill="#eafff6", stroke="#000000", sw=0))
        # stained-glass glow spilling around the window
        for r, a in ((88, 0.10), (120, 0.07), (158, 0.045)):
            self.add(self.ellipse(cx - r, 172 - r * 0.62, 2 * r, 2 * r * 0.62, GREEN, stroke="#000000", sw=0, alpha=a))
        self.add_light(cx, 186, 40, 15, "#86ffc8", anim="pulse", alpha=0.36, speed=2, intensity=2)

    def light_shafts(self):
        beams = [
            ([(1070, 248), (1170, 248), (1090, 800), (960, 800)], 0.055),
            ([(1170, 248), (1330, 248), (1350, 880), (1150, 880)], 0.07),
            ([(1330, 248), (1430, 248), (1540, 800), (1410, 800)], 0.055),
        ]
        for pts, a in beams:
            self.add(self.polygon(pts, "#9fffd8", alpha=a, stroke="#000000", sw=0))
        self.add(self.ellipse(1110, 760, 280, 60, GREEN_HI, stroke="#000000", sw=0, alpha=0.06))

    def brazier(self, cx, cy, r=27, light=True, color=GREEN, dim=None, bright=None):
        self.add(self.disc(cx + 4, cy + 5, r + 5, fill="#000000", stroke="#000000", sw=0, alpha=0.42))
        self.add(self.disc(cx, cy, r, fill="#1a1f29", stroke=INK, sw=3))
        self.add(self.outline(cx - r + 4, cy - r + 4, 2 * r - 8, 2 * r - 8, "#5b6578", 2, 0.7, ell=True))
        for k in range(3):
            a = -math.pi / 2 + (k - 1) * 0.8
            tip = (cx + math.cos(a) * r * 1.22, cy + math.sin(a) * r * 1.22)
            base_l = (cx + math.cos(a - 0.5) * r * 0.6, cy + math.sin(a - 0.5) * r * 0.6)
            base_r = (cx + math.cos(a + 0.5) * r * 0.6, cy + math.sin(a + 0.5) * r * 0.6)
            self.add(self.polygon([base_l, tip, base_r], "#2fae76", stroke="#0b2a20", sw=1.5, alpha=0.92))
        self.add(self.disc(cx, cy, r * 0.62, fill="#1f8a64", stroke="#0a2a20", sw=1.5, alpha=0.95))
        self.add(self.disc(cx - 1, cy - 2, r * 0.4, fill=color, stroke="#000000", sw=0, alpha=0.96))
        self.add(self.disc(cx - 2, cy - 3, r * 0.18, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.96))
        for dx, dy in ((-r * 0.62, -r * 0.86), (r * 0.5, -r * 1.0), (r * 0.9, -r * 0.4)):
            self.add(self.disc(cx + dx, cy + dy, 2.4, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.85))
        if light:
            self.add_light(cx, cy, dim or (30 if r >= 24 else 20), bright or (11 if r >= 24 else 7),
                           color, anim="torch", alpha=0.38, speed=3, intensity=2)

    def ritual_circle(self):
        cx, cy, R = CIRCLE
        self.add(self.disc(cx, cy, R + 34, fill="#081313", stroke="#000000", sw=0, alpha=0.55))
        for r, a in ((R + 24, 0.05), (R, 0.07), (R * 0.72, 0.08), (160, 0.12)):
            self.add(self.disc(cx, cy, r, fill=GREEN, stroke="#000000", sw=0, alpha=a))
        # main rings
        for r, sw, a in ((R, 4.5, 0.9), (R - 32, 2.2, 0.75), (R - 88, 3, 0.82),
                         (R - 150, 2.2, 0.65), (136, 3, 0.85), (80, 2, 0.7)):
            self.add(self.outline(cx - r, cy - r, 2 * r, 2 * r, EMERALD, sw, a, ell=True))
        # glyph band between R-88 and R-32
        for i in range(48):
            a = math.tau * i / 48
            r1, r2 = R - 82, R - 38
            px1, py1 = cx + math.cos(a) * r1, cy + math.sin(a) * r1
            px2, py2 = cx + math.cos(a) * r2, cy + math.sin(a) * r2
            if i % 4 == 0:
                self.add(self.line(px1, py1, px2, py2, EMERALD, 2.6, 0.82))
                mx, my = (px1 + px2) / 2, (py1 + py2) / 2
                self.add(self.disc(mx, my, 4.4, fill=GREEN_HI, stroke="#0d3b26", sw=1, alpha=0.92))
            elif i % 2 == 0:
                self.add(self.line(px1, py1, px2, py2, GREEN_MID, 2, 0.68))
                dx, dy = math.cos(a + 0.5) * 7, math.sin(a + 0.5) * 7
                self.add(self.line(px1 + dx, py1 + dy, px2 - dx, py2 - dy, GREEN_MID, 1.8, 0.55))
            else:
                self.add(self.line(px1, py1, px2, py2, GREEN_MID, 1.5, 0.5))
        # eight-pointed star sigil
        star = []
        for i in range(16):
            a = math.tau * i / 16 - math.pi / 2
            r = 204 if i % 2 == 0 else 84
            star.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        self.add(self.polygon(star, "#113a30", alpha=0.5, stroke=EMERALD, sw=2.6))
        # spokes and nodes
        for i in range(8):
            a = math.tau * i / 8 + math.pi / 8
            self.add(self.line(cx + math.cos(a) * 82, cy + math.sin(a) * 82,
                               cx + math.cos(a) * 134, cy + math.sin(a) * 134, EMERALD, 2.2, 0.72))
            self.add(self.disc(cx + math.cos(a) * 108, cy + math.sin(a) * 108, 4.6,
                               fill=GREEN_HI, stroke="#06130f", sw=1, alpha=0.92))
        # central eye sigil
        self.add(self.disc(cx, cy, 80, fill="#0b2620", stroke=EMERALD, sw=2.4, alpha=0.92))
        self.add(self.ellipse(cx - 56, cy - 29, 112, 58, "#7dffc0", stroke="#0e3b2d", sw=3, alpha=0.88))
        self.add(self.ellipse(cx - 46, cy - 22, 92, 44, "#c8ffe4", stroke="#0e3b2d", sw=2, alpha=0.9))
        self.add(self.disc(cx, cy, 22, fill="#0b2a24", stroke="#08201a", sw=2.5))
        self.add(self.disc(cx, cy, 8.5, fill="#d6ffee", stroke="#000000", sw=0))
        self.add(self.disc(cx - 3, cy - 3, 3.2, fill="#ffffff", stroke="#000000", sw=0))
        # cardinal nodes on the outer ring
        for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
            px, py = cx + math.cos(a) * R, cy + math.sin(a) * R
            self.add(self.disc(px, py, 11, fill="#0d3328", stroke=EMERALD, sw=2.2))
            self.add(self.disc(px, py, 4.4, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.95))
        self.caption("Ritual circle", cx - 56, cy + R + 14, 112, tc="#b9ffd9")
        self.add_light(cx, cy, 46, 18, GREEN, anim="pulse", alpha=0.36, speed=2, intensity=2)

    def rune_station(self, cx, cy, glyph="diamond"):
        self.add(self.disc(cx, cy, 48, fill="#0a1c19", stroke="#04100d", sw=3, alpha=0.95))
        self.add(self.disc(cx, cy, 44, fill="#0d241f", stroke=EMERALD, sw=2.8, alpha=0.92))
        self.add(self.outline(cx - 36, cy - 36, 72, 72, GREEN_HI, 1.6, 0.6, ell=True))
        for i in range(8):
            a = math.tau * i / 8 + math.pi / 8
            self.add(self.line(cx + math.cos(a) * 34, cy + math.sin(a) * 34,
                               cx + math.cos(a) * 43, cy + math.sin(a) * 43, EMERALD, 2.2, 0.8))
        # glyph in the centre
        if glyph == "diamond":
            self.add(self.polygon([(cx, cy - 17), (cx + 13, cy), (cx, cy + 17), (cx - 13, cy)],
                                  "#123b30", stroke=GREEN_HI, sw=2.2, alpha=0.95))
            self.add(self.line(cx, cy - 10, cx, cy + 10, GREEN_HI, 2, 0.85))
        elif glyph == "eye":
            self.add(self.ellipse(cx - 16, cy - 9, 32, 18, "#123b30", stroke=GREEN_HI, sw=2.2, alpha=0.95))
            self.add(self.disc(cx, cy, 5, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.95))
        elif glyph == "zig":
            self.add(self.line(cx - 12, cy - 10, cx, cy + 4, GREEN_HI, 2.6, 0.9))
            self.add(self.line(cx, cy + 4, cx + 12, cy - 12, GREEN_HI, 2.6, 0.9))
            self.add(self.line(cx - 10, cy + 10, cx + 10, cy + 10, EMERALD, 2, 0.8))
        else:
            self.add(self.polygon([(cx, cy - 15), (cx + 14, cy + 11), (cx - 14, cy + 11)],
                                  "#123b30", stroke=GREEN_HI, sw=2.2, alpha=0.95))
            self.add(self.disc(cx, cy + 3, 4, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.95))
        self.caption("Rune circle", cx - 48, cy + 54, 96, tc="#b6ffd0")
        self.add_light(cx, cy, 18, 6, GREEN_HI, anim="pulse", alpha=0.30, speed=2, intensity=2)

    def dais(self):
        for i, (x, y, w, h, base, hi, sw) in enumerate(DAIS_TIERS):
            self.add(self.rect(x + 6, y + 8, w, h, "#000000", stroke="#000000", sw=0, alpha=0.42))
            self.add(self.rect(x, y, w, h, base, stroke=INK, sw=3.5))
            self.add(self.outline(x + 7, y + 7, w - 14, h - 14, hi, 2, 0.6))
            # polished slab seams
            for sx in range(int(x + 62), int(x + w - 30), 62):
                self.add(self.line(sx, y + 10, sx, y + h - 12, "#0c0e14", 1.6, 0.5))
            self.add(self.line(x + 12, y + h / 2, x + w - 12, y + h / 2, "#0c0e14", 1.4, 0.4))
            # gold inlay and glowing step edge on the south face
            self.add(self.line(x + 14, y + h - 13, x + w - 14, y + h - 13, GOLD, 2.6, 0.78))
            for gx in range(int(x + 34), int(x + w - 24), 62):
                self.add(self.polygon([(gx, y + h - 22), (gx + 8, y + h - 13), (gx, y + h - 4), (gx - 8, y + h - 13)],
                                      "#3a2c12", stroke=GOLD, sw=1.2, alpha=0.85))
            self.add(self.rect(x + 4, y + h, w - 8, 10, "#0a0c12", stroke=INK, sw=2))
            self.add(self.line(x + 10, y + h + 2, x + w - 10, y + h + 2, "#4b5570", 2, 0.65))
            self.add(self.line(x, y + h - 2, x + w, y + h - 2, "#05060a", 4, 0.8))
        # inlaid sigil under the Grand Wizard's starting square (1250, 470)
        cx, cy = BOSS_SPOT
        self.add(self.disc(cx, cy, 62, fill="#141a28", stroke=INK, sw=2, alpha=0.9))
        self.add(self.outline(cx - 56, cy - 56, 112, 112, GOLD, 2.2, 0.7, ell=True))
        self.add(self.outline(cx - 44, cy - 44, 88, 88, EMERALD, 1.6, 0.55, ell=True))
        star = []
        for i in range(16):
            a = math.tau * i / 16 - math.pi / 2
            r = 42 if i % 2 == 0 else 20
            star.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        self.add(self.polygon(star, "#12342c", stroke=EMERALD, sw=1.6, alpha=0.6))
        self.add(self.disc(cx, cy, 9, fill="#0c2a22", stroke=GOLD, sw=1.5))

    def throne(self):
        cx, cy = THRONE
        self.add(self.ellipse(cx - 78, cy - 58, 164, 128, "#000000", stroke="#000000", sw=0, alpha=0.42))
        # tall backrest
        back = [(cx - 66, cy + 30), (cx - 72, cy - 14), (cx - 46, cy - 32), (cx - 24, cy - 50),
                (cx, cy - 64), (cx + 24, cy - 50), (cx + 46, cy - 32), (cx + 72, cy - 14),
                (cx + 66, cy + 30)]
        self.add(self.polygon(back, "#1b2030", stroke=INK, sw=3.5))
        self.add(self.polygon([(cx - 52, cy + 24), (cx - 56, cy - 12), (cx - 34, cy - 26),
                               (cx - 16, cy - 40), (cx, cy - 50), (cx + 16, cy - 40),
                               (cx + 34, cy - 26), (cx + 56, cy - 12), (cx + 52, cy + 24)],
                              "#232a3e", stroke="#4a5574", sw=1.6, alpha=0.9))
        for gx, gy, r in ((cx - 32, cy - 12, 7), (cx, cy - 26, 9), (cx + 32, cy - 12, 7)):
            self.add(self.disc(gx, gy, r, fill="#1d8a63", stroke=GOLD, sw=2))
            self.add(self.disc(gx - 1, gy - 2, r * 0.42, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.95))
        self.add(self.line(cx - 66, cy - 14, cx, cy - 64, GOLD, 2.4, 0.85))
        self.add(self.line(cx + 66, cy - 14, cx, cy - 64, GOLD, 2.4, 0.85))
        # armrests with gold caps and claw feet
        for sx in (-1, 1):
            ax = cx + sx * 66 - 13
            self.add(self.rect(ax, cy - 8, 26, 78, "#252b3d", stroke=INK, sw=2.8))
            self.add(self.rect(ax + 4, cy - 3, 18, 68, "#303850", stroke="#4a5574", sw=1.2, alpha=0.8))
            self.add(self.disc(ax + 13, cy - 4, 10, fill="#2f3850", stroke=GOLD, sw=2))
            self.add(self.disc(ax + 13, cy + 66, 8, fill=IRON, stroke=INK, sw=2))
        # velvet seat with diamond tufting
        self.add(self.rect(cx - 46, cy - 2, 92, 66, "#2c1b3e", stroke=GOLD, sw=2.8))
        self.add(self.outline(cx - 39, cy + 5, 78, 52, "#6b4b9a", 1.6, 0.8))
        for tx, ty in ((cx - 22, cy + 16), (cx, cy + 14), (cx + 22, cy + 16),
                       (cx - 12, cy + 34), (cx + 12, cy + 34), (cx, cy + 50)):
            self.add(self.disc(tx, ty, 3.2, fill="#7b5bb0", stroke="#160d24", sw=1))
        # footstool
        self.add(self.rect(cx - 38, cy + 72, 76, 18, "#141a28", stroke=INK, sw=2.5))
        self.add(self.outline(cx - 33, cy + 76, 66, 10, GOLD, 1.6, 0.75))
        self.add(self.disc(cx, cy + 81, 4, fill="#0f3a2c", stroke=GREEN_MID, sw=1))

    def shelf_row(self, x, y, w, h=54):
        self.drop_shadow(x, y, w, h, off=4, alpha=0.44)
        self.add(self.rect(x, y, w, h, "#171019", stroke=INK, sw=2.5))
        self.add(self.rect(x + 4, y + 4, w - 8, h - 8, "#0c0810", stroke="#000000", sw=0))
        pal = ("#2e4a3a", "#3d2a55", "#5a2638", "#2c3f55", "#5e4a22", "#3f2e22", "#1f5a4a", "#704a1c", "#4a2a5e")
        rows = 2
        for row in range(rows):
            ry = y + 5 + row * (h - 10) / rows
            row_h = (h - 12) / rows
            self.add(self.line(x + 5, ry + row_h, x + w - 5, ry + row_h, "#060509", 2.2, 0.85))
            rx = x + 6
            i = 0
            while rx < x + w - 7:
                bw = 6 + ((i * 7 + row * 3 + int(rx)) % 5) * 1.7
                if i % 9 == 4:
                    bw = 4
                bh = (row_h - 2) * (0.68 + ((i * 5 + row * 2 + int(rx // 3)) % 5) * 0.065)
                if rx + bw > x + w - 6:
                    bw = x + w - 6 - rx
                col = pal[(i * 3 + row * 5 + int(rx // 7)) % len(pal)]
                self.add(self.rect(rx, ry + row_h - bh, bw, bh, col, stroke="#06050a", sw=1, alpha=0.96))
                if i % 5 == 2:
                    self.add(self.line(rx + bw / 2, ry + row_h - bh + 3, rx + bw / 2, ry + row_h - 2, GOLD, 1.2, 0.7))
                rx += bw + 1.5
                i += 1
        for sx, sy in ((x + 2, y + 2), (x + w - 2, y + 2), (x + 2, y + h - 2), (x + w - 2, y + h - 2)):
            self.add(self.disc(sx, sy, 3.2, fill=GOLD, stroke="#4a3a14", sw=1))

    def potion(self, cx, cy, color="#5fd68a", r=10):
        self.add(self.disc(cx + 2, cy + 3, r + 2, fill="#000000", stroke="#000000", sw=0, alpha=0.4))
        self.add(self.rect(cx - r * 0.36, cy - r * 1.75, r * 0.72, r * 0.9, "#3b3230", stroke=INK, sw=1.2))
        self.add(self.rect(cx - r * 0.52, cy - r * 2.1, r * 1.04, r * 0.5, "#9c7b45", stroke=INK, sw=1.2))
        self.add(self.disc(cx, cy, r, fill=color, stroke="#0b1f18", sw=2, alpha=0.95))
        self.add(self.disc(cx - r * 0.2, cy - r * 0.25, r * 0.62, fill=F.shade(color, 0.35), stroke="#000000", sw=0, alpha=0.8))
        self.add(self.disc(cx - r * 0.42, cy - r * 0.45, r * 0.2, fill="#ffffff", stroke="#000000", sw=0, alpha=0.85))
        self.add(self.outline(cx - r, cy - r, 2 * r, 2 * r, F.shade(color, -0.4), 1.4, 0.8, ell=True))

    def open_tome(self, cx, cy, w=58, h=40, rot=0, glow=False):
        self.add(self.rect(cx - w / 2 - 4, cy - h / 2 - 3, w + 8, h + 6, "#3a2415", stroke=INK, sw=2, rotation=rot))
        self.add(self.rect(cx - w / 2, cy - h / 2, w / 2 - 1, h, PAPER, stroke="#8a7c5f", sw=1.2, rotation=rot))
        self.add(self.rect(cx + 1, cy - h / 2, w / 2 - 1, h, "#d6c9a4", stroke="#8a7c5f", sw=1.2, rotation=rot))
        self.add(self.line(cx, cy - h / 2, cx, cy + h / 2, "#6e5d41", 2, 0.9))
        for k in range(3):
            yy = cy - h / 2 + 7 + k * 7
            self.add(self.line(cx - w / 2 + 5, yy, cx - 5, yy, "#8c7f66", 1.4, 0.75))
            self.add(self.line(cx + 5, yy, cx + w / 2 - 5, yy, "#8c7f66", 1.4, 0.75))
        if glow:
            self.add(self.disc(cx, cy, 4.2, fill=EMERALD, stroke="#0d3b26", sw=1))
            self.add(self.outline(cx - 9, cy - 9, 18, 18, EMERALD, 1.4, 0.6, ell=True))

    # -- studies ---------------------------------------------------------------
    def west_study(self):
        self.shelf_row(230, 128, 600, 54)
        cx, cy = DESK
        self.rug(382, 352, 200, 150, fill="#2f2147", trim=GOLD)
        self.drop_shadow(400, 395, 160, 70, off=5, alpha=0.42)
        self.wood_surface(400, 395, 160, 70, fill="#2e1f18", step=9)
        self.open_tome(cx - 8, cy - 4, 62, 42, rot=-4, glow=True)
        self.candle_dot(540, 410)
        self.add(self.disc(540, 416, 8, fill="#2b2620", stroke=INK, sw=1.5))
        self.add(self.disc(432, 450, 6, fill="#1b1e26", stroke=INK, sw=1.5))
        self.add(self.line(436, 446, 452, 426, "#d8d0bd", 2.2, 0.9))
        self.add(self.rect(524, 438, 28, 20, "#3f2a1c", stroke=INK, sw=1.5, rotation=-8))
        self.add(self.rect(528, 441, 22, 14, "#c4b68f", stroke="#7a6c4f", sw=1, rotation=-8))
        self.paper_sheet(414, 404, 16, 20, rot=14)
        self.chair(cx, 482, "n", cushion=PURPLE_HI)
        self.caption("Reading desk", 424, 500, 112, tc="#ffe8bf")
        self.add_light(520, 420, 20, 7, "#ffd08a", anim="torch", alpha=0.34, speed=3, intensity=2)
        self.hidden_note("2 rare Shadowfen tomes (150 gp); the upper shelves hold common occult books.",
                         388, 372, 250, 18, color="#ffe0a0", flags={"loot": "reading-desk", "part": PART})

    def east_lab(self):
        self.shelf_row(1670, 128, 600, 54)
        cx, cy = ALCHEMY
        self.rug(1892, 352, 256, 152, fill="#173a33", trim=GOLD)
        self.drop_shadow(1920, 385, 200, 90, off=5, alpha=0.42)
        self.wood_surface(1920, 385, 200, 90, fill="#241a16", step=9)
        # stained work cloth
        self.add(self.rect(1940, 392, 122, 62, "#15382f", stroke="#0c231e", sw=1.5, alpha=0.92))
        self.add(self.outline(1944, 396, 114, 54, GOLD, 1.2, 0.55))
        # emerald potions of transformation
        for px, py in ((1956, 412), (1982, 406), (1964, 440), (1992, 444)):
            self.potion(px, py, "#5fd68a", 11)
        # red potions of healing
        self.potion(2076, 408, "#c8443a", 9)
        self.potion(2092, 424, "#c8443a", 9)
        # alembic & burner
        ax, ay = 2046, 412
        self.add(self.ellipse(ax - 17, ay - 14, 34, 30, "#9fd8cf", stroke="#2f5a55", sw=2, alpha=0.7))
        self.add(self.ellipse(ax - 10, ay - 7, 20, 16, "#43d69a", stroke="#0c3a2c", sw=1, alpha=0.85))
        self.add(self.rect(ax - 4, ay - 28, 8, 16, "#7fb8b0", stroke="#2f5a55", sw=1.5, alpha=0.85))
        self.add(self.rect(ax - 9, ay - 32, 18, 6, "#b9d8d2", stroke="#2f5a55", sw=1.2, alpha=0.9))
        self.candle_dot(ax, ay + 26)
        # mortar & pestle
        self.add(self.disc(2024, 450, 11, fill="#4c4a55", stroke=INK, sw=2))
        self.add(self.disc(2024, 450, 7, fill="#2a2830", stroke="#000000", sw=1))
        self.add(self.line(2028, 446, 2040, 432, "#8c8a9c", 3))
        # recipe book, inkpot, rolled scroll
        self.open_tome(2074, 450, 34, 24, rot=6, glow=False)
        self.add(self.disc(1948, 398, 5, fill="#1b1e26", stroke=INK, sw=1.2))
        self.candle_dot(2110, 394)
        self.caption("Potions of transformation", 1924, 486, 192, tc="#b6ffd0")
        self.add_light(2064, 424, 20, 7, "#ffd08a", anim="torch", alpha=0.34, speed=3, intensity=2)
        self.hidden_note("LOOT: 4 potions of transformation (emerald) and 2 potions of healing (red).",
                         1870, 356, 300, 18, color="#b6ffd0", flags={"loot": "alchemy-table", "part": PART})
        self.hidden_note("Potions of transformation: each works as a Potion of Polymorph (wolf, raven or serpent form; 1 hour, concentration).",
                         1870, 372, 330, 18, color="#b6ffd0", flags={"loot": "potions", "part": PART})
        # tribute chest
        tx, ty = CHEST
        self.chest_box(tx - 28, ty - 24, 56, 48)
        for ox, oy, r in ((tx + 30, ty + 22, 4.5), (tx + 38, ty + 16, 4), (tx + 24, ty + 30, 3.6),
                          (tx - 36, ty + 24, 3.8)):
            self.add(self.disc(ox, oy, r, fill=GOLD, stroke="#6e5110", sw=1))
        self.add(self.disc(tx, ty + 2, 5.5, fill="#5fd68a", stroke="#0d3b26", sw=1.5))
        self.caption("Tribute chest", tx - 54, ty + 34, 108, tc="#ffe0a0")
        self.hidden_note("120 gp in blackened coins, the Shadowfen signet ring, and an iron circlet with an emerald (150 gp).",
                         tx - 120, ty - 48, 300, 18, color="#ffe0a0", flags={"loot": "tribute-chest", "part": PART})

    # -- crypts, aisles, pillars, entrance -------------------------------------
    def crypt_niche(self, cx, cy, side):
        sgn = 1 if side == "w" else -1          # direction from wall into the room
        wall_x = 126 if side == "w" else 2374
        rec_x = wall_x if side == "w" else wall_x - 76
        # dark arched recess in the wall
        self.add(self.rect(rec_x, cy - 72, 76, 144, "#030507", stroke="#000000", sw=0))
        self.add(self.disc(rec_x + 38, cy - 72, 38, fill="#030507", stroke="#000000", sw=0))
        self.add(self.disc(rec_x + 38, cy + 72, 38, fill="#030507", stroke="#000000", sw=0))
        self.add(self.outline(rec_x, cy - 72, 76, 144, "#3b3f52", 3, 0.9))
        self.add(self.ellipse(rec_x - 2, cy - 110, 80, 80, "#000000", stroke="#3b3f52", sw=3, alpha=0.9))
        # green necrotic leak glowing out of the niche
        self.add(self.ellipse(rec_x + 14, cy - 30, 62, 60, "#1f8a64", stroke="#000000", sw=0, alpha=0.3))
        # stone sarcophagus slab
        sx0, sy0, sw, sh = cx - 46, cy - 86, 92, 172
        self.add(self.rect(sx0 + 5, sy0 + 6, sw, sh, "#000000", stroke="#000000", sw=0, alpha=0.45))
        self.add(self.rect(sx0, sy0, sw, sh, "#454354", stroke=INK, sw=3))
        self.add(self.rect(sx0 + 5, sy0 + 5, sw - 10, sh - 10, "#56546a", stroke="#2b2935", sw=1.5))
        self.add(self.outline(sx0 + 12, sy0 + 12, sw - 24, sh - 24, "#767393", 1.4, 0.6))
        # lid slid slightly toward the wall, gap leaking emerald light on the room side
        gap_x = sx0 + sw - 13 if side == "w" else sx0 + 1
        self.add(self.rect(gap_x, sy0 + 8, 12, sh - 16, "#06130f", stroke="#000000", sw=0))
        self.add(self.line(gap_x + 6, sy0 + 12, gap_x + 6, sy0 + sh - 12, GREEN, 3, 0.55))
        lid_shift = -7 if side == "w" else 7
        lx0, ly0, lw, lh = sx0 + 10 + lid_shift, sy0 + 10, sw - 20, sh - 20
        self.add(self.rect(lx0, ly0, lw, lh, "#615f78", stroke="#1c1a24", sw=2))
        self.add(self.outline(lx0 + 5, ly0 + 5, lw - 10, lh - 10, "#8a87a8", 1.2, 0.6))
        # carved effigy: hooded head, shoulders, robe, hands on a sword
        ex = lx0 + lw / 2
        self.add(self.disc(ex, ly0 + 26, 13, fill="#7d7aa0", stroke="#26232f", sw=2))
        self.add(self.disc(ex, ly0 + 26, 7, fill="#3b394c", stroke="#1c1a24", sw=1.2))
        self.add(self.polygon([(ex - 22, ly0 + 48), (ex - 14, ly0 + 38), (ex + 14, ly0 + 38), (ex + 22, ly0 + 48),
                               (ex + 15, ly0 + 112), (ex, ly0 + 128), (ex - 15, ly0 + 112)],
                              "#6d6b86", stroke="#26232f", sw=2))
        self.add(self.line(ex, ly0 + 46, ex, ly0 + 118, "#c9c6dd", 3, 0.85))
        self.add(self.line(ex - 10, ly0 + 60, ex + 10, ly0 + 60, GOLD, 3, 0.9))
        self.add(self.polygon([(ex, ly0 + 72), (ex + 7, ly0 + 82), (ex, ly0 + 92), (ex - 7, ly0 + 82)],
                              "#123a2f", stroke=EMERALD, sw=1.6))
        # gold rosettes at the lid corners
        for gx, gy in ((lx0 + 6, ly0 + 6), (lx0 + lw - 6, ly0 + 6), (lx0 + 6, ly0 + lh - 6), (lx0 + lw - 6, ly0 + lh - 6)):
            self.add(self.disc(gx, gy, 3.4, fill=GOLD, stroke="#4a3a14", sw=1))
        # candles and bones around the niche
        self.candle_dot(rec_x + 6 if side == "w" else rec_x + 70, cy - 52)
        self.candle_dot(rec_x + 6 if side == "w" else rec_x + 70, cy + 52)
        self.bone_pile(cx - sgn * 78, cy + 70, 15)
        self.caption("Crypt niche", cx - 50, cy + 92, 100, tc="#b6ffd0")

    def embalming_slab(self):
        cx, cy = SLAB
        self.add(self.rect(cx - 62, cy - 104, 124, 208, "#000000", stroke="#000000", sw=0, alpha=0.4))
        self.add(self.rect(cx - 58, cy - 100, 116, 200, "#3a3846", stroke=INK, sw=3))
        self.add(self.rect(cx - 51, cy - 93, 102, 186, "#4b495c", stroke="#26242f", sw=1.8))
        self.add(self.outline(cx - 44, cy - 86, 88, 172, "#7a7798", 1.4, 0.55))
        # dark stains and spilled embalming fluid
        for ox, oy, rx, ry, a in ((-18, 58, 26, 18, 0.35), (24, -64, 20, 14, 0.3), (30, 30, 16, 22, 0.22)):
            self.add(self.ellipse(cx + ox - rx, cy + oy - ry, 2 * rx, 2 * ry, "#1a1016", stroke="#000000", sw=0, alpha=a))
        # shrouded body
        self.add(self.ellipse(cx - 14, cy - 60, 28, 28, "#cfc8b6", stroke="#8b8473", sw=2))
        self.add(self.polygon([(cx - 32, cy - 42), (cx - 22, cy - 50), (cx + 22, cy - 50), (cx + 32, cy - 42),
                               (cx + 20, cy + 66), (cx, cy + 86), (cx - 20, cy + 66)],
                              "#d8d1bf", stroke="#8b8473", sw=2))
        self.add(self.line(cx - 26, cy - 22, cx + 26, cy + 14, "#b3ab97", 2, 0.7))
        self.add(self.line(cx + 26, cy - 22, cx - 26, cy + 14, "#b3ab97", 2, 0.7))
        self.add(self.line(cx - 30, cy + 36, cx + 30, cy + 48, "#b3ab97", 2, 0.65))
        for ex in (cx - 5, cx + 5):
            self.add(self.disc(ex, cy - 60, 2.6, fill=GOLD, stroke="#6e5110", sw=1))
        self.add(self.polygon([(cx, cy + 46), (cx + 9, cy + 58), (cx, cy + 70), (cx - 9, cy + 58)],
                              "#1a8a63", stroke=EMERALD, sw=1.8, alpha=0.9))
        self.candle_dot(cx + 68, cy - 78)
        self.candle_dot(cx + 68, cy + 78)
        self.bone_pile(cx - 60, cy + 124, 15)
        self.caption("Embalming slab", cx - 62, cy + 104, 124, tc="#cfe8e0")
        self.add_light(cx, cy, 16, 5, GREEN_HI, anim="pulse", alpha=0.28, speed=2, intensity=2)
        self.hidden_note("Optional: one more corpse rises here if fewer than 4 Zombies have been raised.",
                         cx - 96, cy + 132, 330, 18, color="#b6ffd0", flags={"corpse": True, "part": PART})

    def shadow_mirror(self):
        cx, cy = MIRROR
        self.add(self.disc(cx, cy, 82, fill="#000000", stroke="#000000", sw=0, alpha=0.45))
        self.add(self.disc(cx, cy, 78, fill="#0c1120", stroke=INK, sw=3.5))
        self.add(self.outline(cx - 73, cy - 73, 146, 146, EMERALD, 2.6, 0.7, ell=True))
        self.add(self.disc(cx, cy, 65, fill="#050b12", stroke="#1d4f4f", sw=3))
        # swirling mists
        self.add(self.ellipse(cx - 44, cy - 34, 62, 44, "#12403c", stroke="#000000", sw=0, alpha=0.55, rotation=30))
        self.add(self.ellipse(cx - 6, cy - 8, 56, 38, "#1c6156", stroke="#000000", sw=0, alpha=0.45, rotation=-25))
        self.add(self.ellipse(cx - 30, cy - 10, 34, 24, "#2fa58a", stroke="#000000", sw=0, alpha=0.35))
        pts = []
        for i in range(34):
            a = i * 0.42
            r = 6 + i * 1.62
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.92))
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            self.add(self.line(ax, ay, bx, by, GREEN_HI, 1.8, 0.45))
        # rune stones around the rim
        for i in range(6):
            a = math.tau * i / 6 + math.pi / 6
            nx, ny = cx + math.cos(a) * 78, cy + math.sin(a) * 78
            self.add(self.disc(nx, ny, 9, fill="#1a2030", stroke=INK, sw=2))
            self.add(self.polygon([(nx, ny - 5), (nx + 4, ny), (nx, ny + 5), (nx - 4, ny)],
                                  "#12483c", stroke=EMERALD, sw=1.2))
        # obsidian shards jutting from the rim
        for a, ln in ((0.5, 26), (2.4, 22), (4.1, 28), (5.5, 22)):
            bx, by = cx + math.cos(a) * 70, cy + math.sin(a) * 70
            tx, ty = cx + math.cos(a) * (70 + ln), cy + math.sin(a) * (70 + ln)
            px, py = -math.sin(a) * 9, math.cos(a) * 9
            self.add(self.polygon([(bx + px, by + py), (tx, ty), (bx - px, by - py)],
                                  "#1d2334", stroke=INK, sw=2))
        self.caption("Shadow mirror", cx - 56, cy + 84, 112, tc="#9fffe0")
        self.add_light(cx, cy, 20, 7, "#6fffd0", anim="pulse", alpha=0.32, speed=2, intensity=2)
        self.hidden_note("Shadow Step anchor: dim light or darkness (mirror, braziers, behind pillars, niches).",
                         cx - 150, cy + 104, 330, 18, color="#9fffe0", flags={"shadowStep": True, "part": PART})

    def pillars(self):
        for cx, cy in PILLARS:
            self.pillar_walls(cx, cy)
            self.add(self.rect(cx - 48, cy - 44, 96, 96, "#000000", stroke="#000000", sw=0, alpha=0.42))
            self.add(self.polygon(octagon(cx, cy, 48), "#0b0e15", stroke=INK, sw=3.5))
            self.add(self.polygon(octagon(cx, cy, 40), "#1d2230", stroke="#343b52", sw=2.2))
            self.add(self.polygon(octagon(cx, cy, 31), "#262c3e", stroke="#11141c", sw=1.8))
            # bevel highlights on the upper-left facets
            for i in range(8):
                ox, oy = math.cos(math.pi / 8 + math.tau * i / 8), math.sin(math.pi / 8 + math.tau * i / 8)
                col = "#5a6380" if (ox + oy) < -0.4 else ("#434b63" if (ox + oy) < 0.5 else "#12151d")
                self.add(self.line(cx + ox * 32, cy + oy * 32, cx + ox * 39, cy + oy * 39, col, 2.4, 0.8))
            # emerald rune ring in the capital
            self.add(self.disc(cx, cy, 17, fill="#0c1a1a", stroke="#050b0b", sw=2))
            self.add(self.outline(cx - 14, cy - 14, 28, 28, EMERALD, 1.8, 0.8, ell=True))
            for i in range(4):
                a = math.tau * i / 4 + math.pi / 4
                self.add(self.line(cx + math.cos(a) * 6, cy + math.sin(a) * 6,
                                   cx + math.cos(a) * 14, cy + math.sin(a) * 14, GREEN_MID, 1.8, 0.85))
            self.add(self.disc(cx, cy, 4.2, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.9))
            # small cracks
            self.add(self.line(cx - 30, cy + 12, cx - 16, cy + 22, "#080a0f", 1.8, 0.7))
            self.add_light(cx, cy, 18, 6, "#7fe8c8", anim="pulse", alpha=0.30, speed=2, intensity=2)

    def guardian_statue(self, cx, cy):
        self.statue_walls(cx, cy)
        self.add(self.rect(cx - 40, cy - 36, 80, 80, "#000000", stroke="#000000", sw=0, alpha=0.42))
        self.add(self.rect(cx - 36, cy - 36, 72, 72, "#1a1e2a", stroke=INK, sw=3))
        self.add(self.outline(cx - 30, cy - 30, 60, 60, GOLD, 1.8, 0.65))
        self.add(self.outline(cx - 25, cy - 25, 50, 50, "#3f475e", 1.4, 0.6))
        # hooded stone figure seen from above
        self.add(self.ellipse(cx - 25, cy - 18, 50, 44, "#2c3146", stroke=INK, sw=2.5))
        self.add(self.ellipse(cx - 17, cy + 10, 34, 24, "#363c54", stroke=INK, sw=2))
        self.add(self.disc(cx, cy - 6, 20, fill="#3d445e", stroke=INK, sw=2.5))
        self.add(self.disc(cx, cy - 4, 12, fill="#080b11", stroke="#1b2030", sw=2))
        self.add(self.disc(cx - 4.5, cy - 5, 2.4, fill=EMERALD, stroke="#000000", sw=0, alpha=0.95))
        self.add(self.disc(cx + 4.5, cy - 5, 2.4, fill=EMERALD, stroke="#000000", sw=0, alpha=0.95))
        self.add(self.line(cx - 20, cy + 24, cx + 22, cy + 24, "#8f8aa8", 3, 0.85))
        self.add(self.line(cx - 14, cy - 28, cx, cy - 36, GOLD, 2, 0.75))
        self.add(self.line(cx + 14, cy - 28, cx, cy - 36, GOLD, 2, 0.75))

    def entrance(self):
        dx1, dy1, dx2, dy2 = DOOR
        mid = (dx1 + dx2) / 2
        # stone jambs with emerald caps
        for jx in (dx1 - 26, dx2):
            self.add(self.rect(jx, 1874, 26, 52, "#232838", stroke=INK, sw=3))
            self.add(self.outline(jx + 4, 1878, 18, 44, "#49526a", 1.6, 0.65))
            self.add(self.disc(jx + 13, 1900, 6, fill="#1d8a63", stroke=GOLD, sw=1.8))
            self.add(self.disc(jx + 12, 1899, 2.4, fill=GREEN_HI, stroke="#000000", sw=0))
        # closed iron-bound double doors (drawn; the Wall documents open separately)
        self.add(self.rect(dx1, 1882, dx2 - dx1, 36, "#0a0c12", stroke=INK, sw=2))
        for lx, w in ((dx1 + 3, 95), (mid + 2, 95)):
            self.add(self.rect(lx, 1884, w, 32, "#1c2130", stroke=INK, sw=2.5))
            self.add(self.rect(lx + 5, 1889, w - 10, 22, "#262c40", stroke="#3f475e", sw=1.4, alpha=0.9))
            for bx in (lx + 20, lx + w - 24):
                self.add(self.line(bx, 1886, bx, 1914, IRON, 5))
                self.add(self.line(bx - 2, 1886, bx - 2, 1914, "#6b768e", 1.2, 0.6))
        self.add(self.disc(mid - 9, 1900, 5.5, fill=GOLD, stroke="#4a3a14", sw=1.5))
        self.add(self.disc(mid + 9, 1900, 5.5, fill=GOLD, stroke="#4a3a14", sw=1.5))
        self.add(self.polygon([(mid, 1886), (mid + 12, 1900), (mid, 1914), (mid - 12, 1900)],
                              "#0f3a2c", stroke=EMERALD, sw=2.2, alpha=0.95))
        self.add(self.disc(mid, 1900, 4.2, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.95))
        # threshold sigil inside the doors
        self.add(self.line(1178, 1866, 1322, 1866, EMERALD, 2.4, 0.55))
        for sx in (1184, 1316):
            self.add(self.polygon([(sx, 1858), (sx + 8, 1866), (sx, 1874), (sx - 8, 1866)],
                                  "#123a2f", stroke=EMERALD, sw=1.4, alpha=0.9))
        # exterior landing steps below the door
        for i, (sx, sy, sw, sh) in enumerate(((1100, 1922, 300, 20), (1080, 1944, 340, 20), (1056, 1966, 388, 24))):
            self.add(self.rect(sx, sy, sw, sh, "#10141e", stroke=INK, sw=2.5))
            self.add(self.line(sx + 8, sy + 3, sx + sw - 8, sy + 3, "#39415a", 1.8, 0.55))
            for tx in range(int(sx + 36), int(sx + sw - 20), 48):
                self.add(self.line(tx, sy + 5, tx, sy + sh - 3, "#07090d", 1.4, 0.5))
        for px, py in ((1052, 1946), (1448, 1946)):
            self.brazier(px, py, 17, light=False)
        # inside flanking braziers
        for px, py in ((1050, 1750), (1450, 1750)):
            self.brazier(px, py, 26)
        # hooded guardian statues
        for sx, sy in STATUES:
            self.guardian_statue(sx, sy)

    def wall_banner(self, x, y, w, h, fill="#2c1b40", trim=GOLD):
        pts = [(x, y), (x + w, y), (x + w, y + h), (x + w / 2, y + h - 10), (x, y + h)]
        self.add(self.polygon([(px + 3, py + 4) for px, py in pts], "#000000", alpha=0.35))
        self.add(self.polygon(pts, fill, stroke="#0d0913", sw=1.8))
        self.add(self.outline(x + 5, y + 5, w - 10, h - 16, trim, 1.4, 0.75))
        cx, cy = x + w / 2, y + h * 0.4
        self.add(self.polygon([(cx, cy - 11), (cx + 10, cy), (cx, cy + 11), (cx - 10, cy)],
                              "#123a2f", stroke=EMERALD, sw=1.6))
        self.add(self.disc(cx, cy, 3.2, fill=GREEN_HI, stroke="#000000", sw=0, alpha=0.95))
        self.add(self.line(x + w / 2, y + h - 10, x + w / 2, y + h - 30, trim, 2.2, 0.8))
        for fx in range(int(x + 4), int(x + w - 2), 8):
            self.add(self.line(fx, y + h - 2, fx, y + h + 4, "#d9c693", 1.2, 0.7))

    def banners(self):
        for bx in (86, 842, 1614, 2310):
            self.wall_banner(bx, 78, 44, 112, fill="#2c1b40" if bx in (86, 1614) else "#173a34")
        self.wall_banner(62, 470, 76, 132, fill="#2c1b40")
        self.wall_banner(62, 1560, 76, 132, fill="#173a34")
        self.wall_banner(2362, 470, 76, 132, fill="#173a34")
        self.wall_banner(2362, 1560, 76, 132, fill="#2c1b40")

    def aisle_clutter(self):
        # SW corner
        self.crate(158, 1580, 62, 56)
        self.crate(232, 1598, 48, 44)
        self.barrel(318, 1604, 34)
        self.crate(178, 1656, 46, 40)
        self.bone_pile(160, 1716, 16)
        self.sack(260, 1668, 15, "#5d6b52")
        self.sack(288, 1690, 13, "#8c7a54")
        # SE corner
        self.barrel(2338, 1586, 32)
        self.crate(2216, 1592, 58, 52)
        self.crate(2284, 1614, 46, 40)
        self.bone_pile(2328, 1700, 17)
        self.sack(2196, 1664, 15, "#6c5a3c")
        self.sack(2236, 1690, 13, "#4d5b52")
        self.sack(2300, 1712, 14, "#77705e")
        # cobwebs in the corners
        for wx, wy in ((136, 1864), (2364, 1864), (136, 136), (2364, 136)):
            self.web_cluster(wx, wy, 54, 9, 0.34)
        # dust & shadow mist on the floor edges
        for mx, my, rx, ry, a in ((420, 900, 120, 52, 0.15), (1840, 880, 130, 56, 0.15),
                                  (2080, 1500, 150, 60, 0.14), (380, 1500, 140, 56, 0.14)):
            self.add(self.polygon(self.blob(mx, my, rx, ry, 0.22), "#6fbfae", alpha=a))
            self.add(self.polygon(self.blob(mx + 30, my + 8, rx * 0.55, ry * 0.5, 0.24), "#a9d8cf", alpha=a * 0.45))

    def labels(self):
        self.add(self.plaque(f"Shadowfen {EM} The Grand Wizard's Sanctum", 840, 20, 820, 44, fs=24))
        self.add(self.label(f"{AR} Wayfarer's Road {EM} Greymark", 1080, 1928, 340, 22, fs=13, tc="#cbd9d2"))
        self.caption("Grand Wizard's dais", 1120, 656, 260, tc="#ffe6b0")

    # -- GM notes ---------------------------------------------------------------
    def notes(self):
        overview = {
            "key": "shadowfen-overview",
            "title": f"Part 4 {EM} Shadowfen: The Grand Wizard's Sanctum",
            "read": "The black doors of the sanctum swing open on a hall of obsidian and emerald fire. Six pillars march "
                    "toward a tiered dais where the Grand Wizard of Shadowfen waits before a throne of glass. On the floor "
                    "a vast ritual circle crawls with green light. Four hooded acolytes stand at rune circles around it, "
                    "chanting in a hiss that echoes off the stone. On the dais, a tray of emerald vials glitters: the "
                    "potions of transformation he promised you. The Grand Wizard smiles. 'You brought the book after all,' "
                    "he says. 'The potions were never part of the bargain. Acolytes - begin the chorus. Rise, my dead.'",
            "gm": "GOAL: defeat the Grand Wizard of Shadowfen. This is the Part 4 finale boss battle. THE ROOM: the party "
                  "enters through the double doors at the south wall (1150-1350, y 1900) onto the carpet. Six obsidian "
                  "pillars (650/1850, y 650/1050/1450) give cover; two guardian statues flank the entry at (950,1790) and "
                  "(1550,1790). The ritual circle is centred at (1250,1100); the four rune circles are at (1000,850), "
                  "(1500,850), (1000,1350) and (1500,1350). Four crypt niches sit on the side walls at (350,750), "
                  "(2150,750), (350,1350) and (2150,1350). The tiered dais fills the north end; the Grand Wizard starts "
                  "at (1250,470). Acolytes start on the four rune circles; 4 Zombies start at (350,750), (2150,750), "
                  "(650,1650) and (1850,1650). ROUND FLOW: 1) acolytes chant or attack; 2) the Grand Wizard acts on his "
                  "turn and with legendary actions at the end of other creatures' turns; 3) at the end of each round, if "
                  "2+ acolytes are chanting and the Grand Wizard lives, one Zombie rises in a free crypt niche (max 4). "
                  "Run the Shadowfen Boss Battle macro to track chanting acolytes, Soul Ward, boss phase, rounds and "
                  "risen Zombies. Soul Ward ends when fewer than 2 acolytes chant: the wizard drops to AC 15 and loses "
                  "damage reduction 5. At 49 HP or fewer he enters Umbral Form. At 0 HP he dies, the ritual collapses and "
                  "every remaining Zombie drops. SCALING: 3 PCs - wizard 80 HP, 3 acolytes (NW, NE, SW), 2 starting "
                  "Zombies at (350,750) and (2150,750), 1 legendary action per round, max 2 raised. 4 PCs - as printed. "
                  "5 PCs - wizard 115 HP, 4 acolytes, 4 starting Zombies plus 2 more at (1000,650) and (1500,650) on "
                  "round 2, 2 legendary actions per round, max 4 raised. Stat blocks: docs/encounters.md; running "
                  "notes: docs/gm-run-notes.md Part 4."
        }
        boss = {
            "key": "shadowfen-boss",
            "title": "The Grand Wizard of Shadowfen (CR 5, 1,800 XP)",
            "read": "He is tall and spare, wrapped in robes that move like smoke. A circlet of black iron glows above eyes "
                    "like coals. When steel finds him, his body splits into living shadow and his laughter comes from every "
                    "corner of the hall.",
            "gm": "GRAND WIZARD OF SHADOWFEN: AC 15 (17 while Soul Ward), HP 99 (18d8+18), Speed 30 ft. Saves Int +7, "
                  "Wis +4, Cha +6. Resist cold, necrotic; immune charmed, frightened. Darkvision 60 ft, passive Perception "
                  "14. Languages Common, Abyssal, Infernal. UMBRAL BOLT: ranged spell attack +7, range 120 ft, one target. "
                  "Hit: 2d6+3 necrotic. STAFF OF SHADOWFEN: melee spell attack +7, reach 5 ft. Hit: 1d6+3 necrotic. "
                  "SPELLCASTING (Int, DC 15, +7): at will mage hand, prestidigitation; 1st level (4 slots) magic missile, "
                  "shield; 2nd level (3 slots) hold person, misty step, web; 3rd level (2 slots) vampiric touch, animate "
                  "dead. SHADOW STEP (Bonus Action): teleports up to 30 ft to an unoccupied space he can see in dim light "
                  "or darkness (shadow pools, behind pillars, the shadow mirror, beside braziers). LEGENDARY RESISTANCE "
                  "(2/day): if he fails a save, he can succeed instead. LEGENDARY ACTIONS (2 per round, one at a time at "
                  "the end of another creature's turn): Umbral Bolt (costs 1); Shadow Step (costs 1); Dread Command "
                  "(costs 2) - one Zombie or Acolyte he can see within 30 ft moves up to its speed or makes one attack as "
                  "a reaction. SOUL WARD: while 2+ Shadowfen Acolytes chant at their rune circles, his AC is 17 and any "
                  "damage he takes is reduced by 5. UMBRAL FORM: when first reduced to 49 HP or fewer, shadow tears free. "
                  "He becomes resistant to bludgeoning, piercing and slashing from nonmagical attacks, his Umbral Bolt "
                  "deals 3d6+3 necrotic, and he can't be grappled, restrained or knocked prone. AT 0 HP: he dies and the "
                  "ritual ends - every remaining Zombie collapses inert. LOOT: Staff of Shadowfen, iron circlet (150 gp), "
                  "Shadowfen signet, 120 gp in the tribute chest at (2220,300), 2 rare shadow tomes at the reading desk "
                  "(480,430), 4 potions of transformation and 2 potions of healing on the alchemy table (2020,430)."
        }
        acolytes = {
            "key": "shadowfen-acolytes",
            "title": "Shadowfen Acolytes & the Chorus of Shadow",
            "read": "Four hooded figures stand on the rune circles, faces hidden, voices rising in a hissing chant that "
                    "makes the green light pulse in time with their words.",
            "gm": "4 SHADOWFEN ACOLYTES (CR 1/2, 100 XP each): AC 12, HP 22 (5d8), Speed 30 ft, darkvision 60 ft, "
                  "passive Perception 12. SHADOW FLAME (cantrip): ranged spell attack +4, range 60 ft. Hit: 1d8+2 "
                  "necrotic. RITUAL DAGGER: melee or ranged attack +4, reach 5 ft or range 20/60 ft. Hit: 1d4+2 piercing. "
                  "INFLICT WOUNDS (2 1st-level slots): melee spell attack +4, reach 5 ft. Hit: 2d10 necrotic. CHANT OF "
                  "SHADOW (action): while standing on its rune circle, the acolyte chants. It must use its action each "
                  "round to keep chanting; the chant ends if it moves off the circle, is incapacitated, or stops. While 2+ "
                  "acolytes chant, the Grand Wizard has Soul Ward (AC 17, damage taken reduced by 5) and the ritual "
                  "raises one Zombie in a free crypt niche at the end of each round (max 4 raised). BREAK THE CHORUS: "
                  "kill or knock out an acolyte (22 HP, AC 12), shove one off its circle (it can step back and re-chant "
                  "on its turn), or draw it away. Because the ward needs 2 chanters, the party must silence 3 of the 4 "
                  "acolytes to drop it; focused fire can do that in 2 rounds. If fewer than 2 are chanting, the remaining "
                  "free acolytes attack with Shadow Flame or Inflict Wounds instead of chanting."
        }
        undead = {
            "key": "shadowfen-undead",
            "title": "Zombies, Crypt Niches & Ending the Fight",
            "read": "Stone lids grind aside along the walls. Green light spills from the crypt niches as the dead claw "
                    "free of their slabs.",
            "gm": "ZOMBIES: use the existing Zombie actor (CR 1/4, 50 XP): AC 8, HP 15, Speed 20 ft, Slam +3 (1d6+1 "
                  "bludgeoning), Undead Fortitude (DC 5 + damage Con save unless radiant or a critical hit). STARTS: 4 "
                  "Zombies - two already risen near the crypt niches at (350,750) and (2150,750), two shambling in the "
                  "south hall at (650,1650) and (1850,1650). RISING: at the end of each round while 2+ Acolytes chant and "
                  "the Grand Wizard lives, one Zombie rises in a free crypt niche at (350,750), (2150,750), (350,1350) or "
                  "(2150,1350) - maximum 4 raised this way. The Shadowfen Boss Battle macro's End Round button counts "
                  "this automatically. DREAD COMMAND (wizard legendary action, costs 2) can make a Zombie move or attack. "
                  "The embalming slab at (228,1080) holds one more corpse if you want a 5th rising point. ENDING THE "
                  "FIGHT: when the Grand Wizard reaches 0 HP he dies; the ritual collapses and every Zombie in the sanctum "
                  "drops inert at the end of the round. If the party flees through the south doors the wizard does not "
                  "pursue beyond them. AFTER: award 2,400 XP (2,200 with the 3-PC scaling: 1,800 + 3x100 + 2x50). The four "
                  "emerald vials on the alchemy table are the potions of transformation the wizard promised - each works "
                  "as a Potion of Polymorph (wolf, raven or serpent form; 1 hour, concentration). The Sentient Spellbook "
                  "is finally free of Shadowfen's claim; decide what it does next."
        }

        def place(note, x, top):
            text = f"{note['title']}\n\n{note['read']}\n\nGM: {note['gm']}"
            note["w"] = 700
            note["h"] = F.note_height(text)
            note["x"] = x
            note["y"] = top if top is not None else 1984 - note["h"]
            self.gm_note(note)

        place(overview, 24, 14)
        place(boss, 1776, 14)
        place(acolytes, 24, None)
        place(undead, 1776, None)

        # GM-only spot notes around the room
        self.hidden_note("GRAND WIZARD starts here (1250,470). Soul Ward: AC 17, damage taken reduced by 5 while 2+ Acolytes chant.",
                         1004, 676, 492, 18, color="#ffd27f", flags={"boss": True, "part": PART})
        self.hidden_note("RUNE CIRCLES: Acolytes chant here. Rune circles at (1000,850), (1500,850), (1000,1350), (1500,1350).",
                         912, 720, 676, 18, color="#b6ffd0", flags={"runes": True, "part": PART})
        self.hidden_note("ENTRANCE: double doors (1150-1350, y 1900). Party enters here.",
                         1120, 1836, 340, 18, color="#cfe8e0", flags={"entrance": True, "part": PART})
        self.hidden_note("CRYPT NICHES: at the end of each round, 1 Zombie rises in a free niche while 2+ Acolytes chant (max 4).",
                         150, 906, 360, 30, color="#b6ffd0", flags={"crypts": True, "part": PART})

    def finish(self, description, shadowfen):
        scene = F.SceneBuilder.finish(self, description, {}, extra=None)
        flags = scene["flags"][SCOPE]
        flags.pop("forestTrail", None)
        flags["part"] = PART
        flags["shadowfen"] = shadowfen
        return scene


def build_shadowfen():
    b = SanctumBuilder(401, 2500, 2000, nav_order=30)
    b.perimeter_walls()
    b.abyss_margin()
    b.floor()
    b.rug_runner()
    b.light_shafts()
    b.perimeter_wall_visual()
    b.north_window()
    b.ritual_circle()
    for (sx, sy), glyph in zip(STATIONS, ("diamond", "eye", "zig", "triangle")):
        b.rune_station(sx, sy, glyph)
    b.banners()
    b.dais()
    b.throne()
    b.brazier(900, 550, 27)
    b.brazier(1600, 550, 27)
    b.west_study()
    b.east_lab()
    for cx, cy, side in CRYPTS:
        b.crypt_niche(cx, cy, side)
    b.embalming_slab()
    b.shadow_mirror()
    b.aisle_clutter()
    b.entrance()
    b.pillars()
    b.labels()
    b.notes()

    shadowfen = {
        "version": 1,
        "sceneName": SCENE_NAME,
        "read": "The black doors of the sanctum open on a hall of obsidian and emerald fire. Six pillars march toward a "
                "tiered dais where the Grand Wizard of Shadowfen waits before a throne of glass. On the floor a vast "
                "ritual circle crawls with green light. Four hooded Acolytes stand at rune circles around it, chanting in "
                "a hiss that echoes off the stone.",
        "goal": "Defeat the Grand Wizard of Shadowfen. Break the Acolytes' chorus to end his Soul Ward and stop the dead rising.",
        "boss": {
            "name": "Grand Wizard of Shadowfen",
            "x": BOSS_SPOT[0], "y": BOSS_SPOT[1],
            "hp": 99, "umbralHp": 49,
            "ac": 15, "acWard": 17, "wardDr": 5,
            "legendaryActions": 2
        },
        "acolytes": [
            {"id": "nw", "name": "Acolyte — NW rune circle", "short": "NW", "x": STATIONS[0][0], "y": STATIONS[0][1]},
            {"id": "ne", "name": "Acolyte — NE rune circle", "short": "NE", "x": STATIONS[1][0], "y": STATIONS[1][1]},
            {"id": "sw", "name": "Acolyte — SW rune circle", "short": "SW", "x": STATIONS[2][0], "y": STATIONS[2][1]},
            {"id": "se", "name": "Acolyte — SE rune circle", "short": "SE", "x": STATIONS[3][0], "y": STATIONS[3][1]}
        ],
        "crypts": [
            {"id": "nw", "name": "NW crypt niche", "x": CRYPT_SPOTS[0][0], "y": CRYPT_SPOTS[0][1]},
            {"id": "ne", "name": "NE crypt niche", "x": CRYPT_SPOTS[1][0], "y": CRYPT_SPOTS[1][1]},
            {"id": "sw", "name": "SW crypt niche", "x": CRYPT_SPOTS[2][0], "y": CRYPT_SPOTS[2][1]},
            {"id": "se", "name": "SE crypt niche", "x": CRYPT_SPOTS[3][0], "y": CRYPT_SPOTS[3][1]}
        ],
        "zombies": {"initial": 4, "maxRaised": 4},
        "ward": {"minChanters": 2, "dr": 5},
        "entry": {"x": 1250, "y": 1800}
    }

    return b.finish(
        "Part 4, scene 1 of 1. Shadowfen — The Grand Wizard's Sanctum: the Grand Wizard's main hall as one big boss "
        "battle map — ritual circle, four acolyte rune circles, crypt niches, tiered throne dais, obsidian pillars, "
        "Shadowfen studies, alchemy table with the potions of transformation and the Eye of Shadowfen window.",
        shadowfen
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    scene = build_shadowfen()
    path = OUT / SCENE_FILE
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(scene, f, indent=2, ensure_ascii=False)
        f.write("\n")
    doors = sum(1 for w in scene["walls"] if w["door"] != 0)
    print(f"{path.name}: walls={len(scene['walls'])} doors={doors} "
          f"drawings={len(scene['drawings'])} lights={len(scene['lights'])} notes={len(scene['flags'][SCOPE]['roomNotes'])}")


if __name__ == "__main__":
    main()
