"""Builds the five Mournwatch Wood (Part 2) scene JSONs into scenes/.

Part 2 follows the party out of Castle Mournwatch and north through the old
Warden's Walk:

  1. forest-hunters-gate.json   The Hunter's Gate   (wolf pack, snare, wrecked cart)
  2. forest-broken-bridge.json  The Broken Bridge   (river crossing hazards, Mossback the troll)
  3. forest-tangled-hollow.json The Tangled Hollow  (webs, spiders, cocooned traveler)
  4. forest-lantern-glade.json  The Lantern Glade   (lantern-order puzzle, thorn gate)
  5. forest-wardens-gate.json   The Warden's Gate   (the Hollow Warden, final gate)

Run from the project folder:

    python tools/build_forest_scenes.py

Each file is one Foundry VTT Scene document, matching the format produced by
tools/build_castle_scene.py. Scene flags live under the module id
"escape-from-castle-mournwatch"; each forest scene carries a "forestTrail"
object read by the Forest Trail macro. Scene 4 carries the "puzzle" object
read by the Lantern Glade macro (answer hash: fox -> owl -> stag).
"""

import json
import math
import random
import string
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "scenes"

SCOPE = "escape-from-castle-mournwatch"
PART = 2

PUZZLE_ID = "lantern-glade"
LANTERN_ORDER = ["fox", "owl", "stag"]
# FNV-1a of "lanternglade:foxowlstag". Must match CFG.answerHash in
# macros/lantern-glade.js. Rebuild with game.__lanternGladeBuild([...]).
LANTERN_HASH = "0x13333764"

SCENE_NAMES = {
    "hunters-gate": "Mournwatch Wood — The Hunter's Gate",
    "broken-bridge": "Mournwatch Wood — The Broken Bridge",
    "tangled-hollow": "Mournwatch Wood — The Tangled Hollow",
    "lantern-glade": "Mournwatch Wood — The Lantern Glade",
    "wardens-gate": "Mournwatch Wood — The Warden's Gate",
}
SCENE_FILES = {
    "hunters-gate": "forest-hunters-gate.json",
    "broken-bridge": "forest-broken-bridge.json",
    "tangled-hollow": "forest-tangled-hollow.json",
    "lantern-glade": "forest-lantern-glade.json",
    "wardens-gate": "forest-wardens-gate.json",
}

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
INK = "#12140f"
GRASS_DK = "#17251a"
GRASS = "#263d25"
GRASS_LT = "#3a5730"
MOSS = "#4d6a34"
MOSS_HI = "#708b45"
DIRT = "#6b5638"
DIRT_DK = "#463725"
DIRT_LT = "#8a7249"
WATER = "#1b4654"
WATER_MID = "#245c6c"
WATER_HI = "#4a8a99"
WATER_DK = "#11313b"
SAND = "#5d5844"
STONE = "#6e665d"
STONE_DK = "#3b3732"
STONE_HI = "#9a9286"
WOOD = "#6b4423"
WOOD_DK = "#3e2713"
WOOD_LINE = "#22150a"
BARK = "#4b3522"
BARK_DK = "#2a1c10"
BARK_LT = "#6d4e32"
LEAF_DK = "#0f2216"
WEB = "#dad6ca"
SILK = "#cfc9bb"
BONE = "#d8d0bd"
GOLD = "#c9a24a"
TEXT = "#f3e9d2"
TITLE = "#ecd9a0"
MOON = "#cfe4ff"
LANTERN_COLORS = {"fox": "#ffb347", "owl": "#9ad7ff", "stag": "#b8e986"}
LANTERN_GLYPHS = {"fox": "◆", "owl": "●", "stag": "♛"}
LANTERN_NAMES = {"fox": "Fox", "owl": "Owl", "stag": "Stag"}

OAK_PALETTES = [
    ("#14301c", "#24502a", "#3f7238", "#7fa653"),
    ("#17351f", "#2b5a2c", "#4c7d3a", "#8fb055"),
    ("#122d22", "#214b3b", "#376b4b", "#6f9d62"),
    ("#26351a", "#405324", "#64752f", "#9aa64b"),
]
BIRCH_PALETTE = ("#324520", "#4e6526", "#71862f", "#a8b957")
PINE_PALETTE = ("#0f2a1e", "#1b4631", "#2c6041", "#4b8159")


def env(darkness, light_alpha, light_color, moon_hue=0.64):
    return {
        "darknessLevel": darkness, "darknessLock": False,
        "globalLight": {
            "enabled": True, "alpha": light_alpha, "bright": False,
            "color": light_color, "coloration": 1, "luminosity": 0,
            "saturation": 0, "contrast": 0, "shadows": 0,
            "darkness": {"min": 0, "max": 1}
        },
        "cycle": False,
        "base": {"hue": 0, "intensity": 0, "luminosity": 0, "saturation": 0, "shadows": 0},
        "dark": {"hue": moon_hue, "intensity": 0, "luminosity": -0.3, "saturation": 0, "shadows": 0}
    }


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------
def _dist_seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def polyline_dist(px, py, pts):
    return min(_dist_seg(px, py, a[0], a[1], b[0], b[1]) for a, b in zip(pts, pts[1:]))


def shape_rect(w, h):
    return {"type": "r", "width": w, "height": h, "radius": None, "points": []}


def shape_ellipse(w, h):
    return {"type": "e", "width": w, "height": h, "radius": None, "points": []}


def shape_poly(points):
    xs, ys = points[0::2], points[1::2]
    return {"type": "p", "width": max(xs) - min(xs), "height": max(ys) - min(ys),
            "radius": None, "points": points}


def make_wall(x1, y1, x2, y2, door=0, ds=0, flags=None):
    return {
        "light": 20, "sight": 20, "sound": 20, "move": 20,
        "c": [x1, y1, x2, y2], "_id": "", "dir": 0,
        "door": door, "ds": ds,
        "threshold": {"light": None, "sight": None, "sound": None, "attenuation": False},
        "flags": flags or {}
    }


def make_light(x, y, dim, bright, color, anim="torch", alpha=0.5, speed=3, intensity=3):
    return {
        "_id": "", "x": x, "y": y, "elevation": 0, "rotation": 0,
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


def note_height(text):
    lines = 0
    for para in text.split("\n"):
        lines += max(1, math.ceil(len(para) / 82))
    return max(96, 26 + lines * 16)


class SceneBuilder:
    def __init__(self, seed, stage_id, width=2200, height=1600, nav_order=0):
        self.rng = random.Random(seed)
        self.deco = random.Random(seed + 101)
        self.vis = random.Random(seed + 303)
        self.stage_id = stage_id
        self.name = SCENE_NAMES[stage_id]
        self.width = width
        self.height = height
        self.nav_order = nav_order
        self.drawings = []
        self.walls = []
        self.lights = []
        self.room_notes = []
        self.tree_spots = []
        self.initial = {"x": width / 2, "y": height / 2, "scale": 0.45}
        self.backgroundColor = "#0f130e"
        self.environment = env(0.45, 0.45, "#cfe0ff")

    # -- ids ----------------------------------------------------------------
    def uid(self):
        return "".join(self.rng.choices(string.ascii_letters + string.digits, k=16))

    # -- low-level documents ------------------------------------------------
    def drawing(self, shape, x, y, text="", fill="#000000", fill_alpha=0.0,
                stroke="#000000", stroke_width=0, font_size=13,
                text_color=TEXT, hidden=False, fill_type=1, stroke_alpha=1.0,
                font="Signika"):
        return {
            "_id": self.uid(), "author": "GM00000000000000", "shape": shape,
            "x": x, "y": y, "z": 0, "rotation": 0, "bezierFactor": 0,
            "fillType": fill_type, "fillColor": fill, "fillAlpha": fill_alpha,
            "strokeWidth": stroke_width, "strokeColor": stroke, "strokeAlpha": stroke_alpha,
            "texture": None, "text": text, "fontFamily": font,
            "fontSize": font_size, "textColor": text_color, "textAlpha": 1,
            "hidden": hidden, "locked": True, "flags": {},
            "interface": False, "elevation": 0, "sort": 0
        }

    def add(self, *items):
        self.drawings.extend(items)
        return items[0] if items else None

    def rect(self, x, y, w, h, fill, stroke=WOOD_LINE, alpha=1.0, sw=2, text="",
             fs=13, tc=TEXT, hidden=False, rotation=0, stroke_alpha=1.0):
        d = self.drawing(shape_rect(w, h), x, y, text, fill, alpha, stroke, sw,
                         fs, tc, hidden, stroke_alpha=stroke_alpha)
        d["rotation"] = rotation
        return d

    def ellipse(self, x, y, w, h, fill, stroke=WOOD_LINE, alpha=1.0, sw=2, text="",
                fs=13, tc=TEXT, hidden=False, rotation=0, stroke_alpha=1.0):
        d = self.drawing(shape_ellipse(w, h), x, y, text, fill, alpha, stroke, sw,
                         fs, tc, hidden, stroke_alpha=stroke_alpha)
        d["rotation"] = rotation
        return d

    # The primitive helpers below return drawing documents; callers add them
    # to the scene with self.add(...) / b.add(...). caption() and the
    # higher-level prop methods add their own drawings.
    def outline(self, x, y, w, h, stroke, sw=2, alpha=1.0, ell=False, hidden=False):
        shape = shape_ellipse(w, h) if ell else shape_rect(w, h)
        return self.drawing(shape, x, y, "", "#000000", 0.0, stroke, sw,
                            hidden=hidden, fill_type=0, stroke_alpha=alpha)

    def line(self, x1, y1, x2, y2, color, width, alpha=1.0, hidden=False):
        x, y = min(x1, x2), min(y1, y2)
        return self.drawing(shape_poly([x1 - x, y1 - y, x2 - x, y2 - y]), x, y,
                            "", "#000000", 0.0, color, width,
                            hidden=hidden, fill_type=0, stroke_alpha=alpha)

    def polygon(self, pts, fill, alpha=1.0, stroke="#000000", sw=0, hidden=False,
                stroke_alpha=1.0):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x, y = min(xs), min(ys)
        rel = []
        for px, py in pts:
            rel += [px - x, py - y]
        return self.drawing(shape_poly(rel), x, y, "", fill, alpha, stroke, sw,
                            hidden=hidden, fill_type=1 if alpha > 0 else 0,
                            stroke_alpha=stroke_alpha)

    def label(self, text, x, y, w, h, fs=13, tc=TEXT, hidden=False, font="Signika"):
        return self.drawing(shape_rect(w, h), x, y, text, "#000000", 0.0,
                            "#000000", 0, fs, tc, hidden, fill_type=0,
                            font=font)

    def caption(self, text, x, y, w=110, tc="#f6ecd2"):
        bw = min(w, len(text) * 6.4 + 14)
        self.add(self.rect(x + (w - bw) / 2, y - 1, bw, 18, "#0b0d09", stroke="#000000", sw=0,
                           alpha=0.5))
        return self.add(self.label(text, x, y, w, 16, fs=11, tc=tc))

    def plaque(self, text, x, y, w, h=34, fs=22):
        return self.drawing(shape_rect(w, h), x, y, text, "#1b1712", 0.88,
                            GOLD, 2, fs, TITLE, font="Modesto Condensed")

    def tablet(self, text, x, y, w, h, fs=14, fill="#403d37", tc="#ffe6a3",
               stroke="#9a9286", hidden=False):
        return self.drawing(shape_rect(w, h), x, y, text, fill, 0.95,
                            stroke, 2, fs, tc, hidden)

    # -- walls / lights -----------------------------------------------------
    def wall(self, x1, y1, x2, y2, door=0, ds=0, flags=None):
        w = make_wall(x1, y1, x2, y2, door, ds, flags)
        w["_id"] = self.uid()
        self.walls.append(w)
        return w

    def boundary_walls(self, gaps):
        def spans(length, gs):
            cur = 0
            out = []
            for a, c in sorted(gs):
                if a > cur:
                    out.append((cur, a))
                cur = max(cur, c)
            if cur < length:
                out.append((cur, length))
            return out

        for a, c in spans(self.width, gaps.get("north", [])):
            self.wall(a, 0, c, 0)
        for a, c in spans(self.width, gaps.get("south", [])):
            self.wall(a, self.height, c, self.height)
        for a, c in spans(self.height, gaps.get("west", [])):
            self.wall(0, a, 0, c)
        for a, c in spans(self.height, gaps.get("east", [])):
            self.wall(self.width, a, self.width, c)

    def add_light(self, x, y, dim, bright, color, anim="torch", alpha=0.45,
                  speed=3, intensity=3):
        l = make_light(x, y, dim, bright, color, anim, alpha, speed, intensity)
        l["_id"] = self.uid()
        self.lights.append(l)
        return l

    # -- terrain ------------------------------------------------------------
    def fill_ground(self):
        self.add(self.rect(0, 0, self.width, self.height, GRASS_DK, stroke="#000000", sw=0))
        v = self.vis
        for _ in range(90):
            cx, cy = v.uniform(0, self.width), v.uniform(0, self.height)
            rx, ry = v.uniform(90, 300), v.uniform(60, 220)
            col = v.choice((GRASS, GRASS, GRASS_LT, MOSS, "#1a2b1b", DIRT_DK))
            self.add(self.polygon(self.blob(cx, cy, rx, ry, 0.22), col,
                                  alpha=v.uniform(0.16, 0.3)))
        for _ in range(170):
            x, y = v.uniform(0, self.width), v.uniform(0, self.height)
            col = v.choice(("#6d4a2a", "#8a6a3a", "#4d5a25", "#5b3f22"))
            self.add(self.ellipse(x, y, v.uniform(4, 9), v.uniform(3, 6), col,
                                  stroke="#000000", sw=0, alpha=v.uniform(0.25, 0.5)))

    def blob(self, cx, cy, rx, ry, jitter=0.12, n=40):
        pts = []
        phase = self.vis.uniform(0, math.tau)
        for i in range(n):
            a = math.tau * i / n
            k = 1.0 + jitter * math.sin(3 * a + phase) + jitter * 0.5 * math.sin(5 * a + 2 * phase)
            k *= self.vis.uniform(1 - jitter * 0.4, 1 + jitter * 0.4)
            pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
        return pts

    def clearing(self, cx, cy, rx, ry, base=GRASS, mid=GRASS_LT, inner=None, alpha=1.0):
        self.add(self.polygon(self.blob(cx, cy, rx + 18, ry + 18, 0.08), "#101c12",
                              alpha=0.55 * alpha))
        self.add(self.polygon(self.blob(cx, cy, rx, ry, 0.1), base, stroke="#162a18", sw=3,
                              alpha=alpha))
        self.add(self.polygon(self.blob(cx, cy, rx * 0.8, ry * 0.8, 0.12), mid,
                              alpha=0.55 * alpha))
        if inner:
            self.add(self.polygon(self.blob(cx, cy, rx * 0.52, ry * 0.52, 0.14), inner,
                                  alpha=0.5 * alpha))
        for _ in range(int(rx * ry / 9000) + 3):
            px = cx + self.vis.uniform(-rx, rx) * 0.7
            py = cy + self.vis.uniform(-ry, ry) * 0.7
            self.add(self.ellipse(px, py, self.vis.uniform(10, 26), self.vis.uniform(6, 14),
                                  MOSS_HI, stroke="#000000", sw=0, alpha=0.18))

    def smooth(self, pts, steps=8):
        if len(pts) == 2:
            (x1, y1), (x2, y2) = pts
            return [(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps) for i in range(steps + 1)]
        P = [pts[0]] + list(pts) + [pts[-1]]
        out = []
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            for s in range(steps):
                t = s / steps
                t2, t3 = t * t, t * t * t
                out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                                        + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                        + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                                 for k in (0, 1)))
        out.append(tuple(pts[-1]))
        return out

    def _frame(self, samples):
        normals = []
        n = len(samples)
        for i in range(n):
            a = samples[max(0, i - 1)]
            c = samples[min(n - 1, i + 1)]
            tx, ty = c[0] - a[0], c[1] - a[1]
            d = math.hypot(tx, ty) or 1.0
            normals.append((-ty / d, tx / d))
        return normals

    def band(self, samples, normals, o1, o2):
        left = [(x + nx * o2, y + ny * o2) for (x, y), (nx, ny) in zip(samples, normals)]
        right = [(x + nx * o1, y + ny * o1) for (x, y), (nx, ny) in zip(samples, normals)]
        return left + right[::-1]

    def path(self, pts, width=56, color=DIRT, edge=DIRT_DK, center=None):
        if len(pts) < 2:
            return
        samples = self.smooth(pts)
        normals = self._frame(samples)
        hw = width / 2
        self.add(self.polygon(self.band(samples, normals, -hw - 9, hw + 9), "#000000", alpha=0.22))
        self.add(self.polygon(self.band(samples, normals, -hw - 5, hw + 5), edge, alpha=1.0))
        self.add(self.polygon(self.band(samples, normals, -hw, hw), color, alpha=1.0))
        for off in (-hw * 0.42, hw * 0.42):
            self.add(self.polygon(self.band(samples, normals, off - 1.8, off + 1.8), edge, alpha=0.5))
        if center:
            cw = max(4, width * 0.16) / 2
            self.add(self.polygon(self.band(samples, normals, -cw, cw), center, alpha=0.45))
        for i in range(0, len(samples), 6):
            if self.vis.random() < 0.6:
                continue
            x, y = samples[i]
            nx, ny = normals[i]
            side = self.vis.uniform(-hw * 0.95, hw * 0.95)
            sx, sy = x + nx * side, y + ny * side
            r = self.vis.uniform(3, 7)
            col = self.vis.choice((STONE, DIRT_LT, "#5d5548"))
            self.add(self.ellipse(sx - r + 2, sy - r * 0.6 + 2, 2 * r, 1.3 * r, "#000000",
                                  stroke="#000000", sw=0, alpha=0.3))
            self.add(self.ellipse(sx - r, sy - r * 0.6, 2 * r, 1.3 * r, col,
                                  stroke="#23211e", sw=1, alpha=0.9))
        for x, y in (samples[0], samples[-1]):
            self.add(self.ellipse(x - hw - 5, y - hw - 5, width + 10, width + 10, color,
                                  stroke=edge, sw=0))

    def stone_wall(self, x1, y1, x2, y2, thick=18, flags=None, door=0, ds=0, hidden=False):
        self.add(self.line(x1, y1, x2, y2, INK, thick + 5, 1.0, hidden=hidden))
        self.add(self.line(x1, y1, x2, y2, STONE, thick, 1.0, hidden=hidden))
        if y1 == y2:
            self.add(self.line(x1, y1 - thick * 0.22, x2, y2 - thick * 0.22, STONE_HI, max(2, thick * 0.18),
                               0.7, hidden=hidden))
            length = abs(x2 - x1)
            steps = int(length // 44)
            for i in range(1, steps + 1):
                t = i / (steps + 1)
                bx = x1 + (x2 - x1) * t
                self.add(self.line(bx, y1 - thick / 2 + 2, bx, y1 + thick / 2 - 2, STONE_DK,
                                   max(1, thick * 0.1), 0.55, hidden=hidden))
        else:
            self.add(self.line(x1 - thick * 0.22, y1, x2 - thick * 0.22, y2, STONE_HI, max(2, thick * 0.18),
                               0.7, hidden=hidden))
            length = abs(y2 - y1)
            steps = int(length // 44)
            for i in range(1, steps + 1):
                t = i / (steps + 1)
                by = y1 + (y2 - y1) * t
                self.add(self.line(x1 - thick / 2 + 2, by, x1 + thick / 2 - 2, by, STONE_DK,
                                   max(1, thick * 0.1), 0.55, hidden=hidden))
        if door or flags:
            self.wall(x1, y1, x2, y2, door=door, ds=ds, flags=flags)

    # -- vegetation ---------------------------------------------------------
    def tree(self, cx, cy, r=40, collide=False, kind="oak", tone=0, simple=False):
        self.tree_spots.append((cx, cy, r))
        self.add(self.ellipse(cx - r * 0.82 + 8, cy - r * 0.78 + 10, r * 1.64, r * 1.56,
                              "#000000", stroke="#000000", sw=0, alpha=0.3))
        if kind == "pine":
            cols = PINE_PALETTE
            for i, (scale, col) in enumerate(((1.0, cols[0]), (0.72, cols[1]), (0.44, cols[2]))):
                pts = []
                n = 12
                for k in range(n):
                    a = math.tau * k / n + (0.12 if i % 2 else 0.0)
                    rad = r * scale * (1.0 if k % 2 == 0 else 0.66)
                    pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
                self.add(self.polygon(pts, col, stroke=cols[0] if i == 0 else shade(col, -0.3), sw=2 if i == 0 else 1))
            self.add(self.ellipse(cx - r * 0.14, cy - r * 0.14, r * 0.28, r * 0.28,
                                  BARK, stroke=BARK_DK, sw=1))
            if not simple:
                self.add(self.ellipse(cx - r * 0.13, cy - r * 0.22, r * 0.2, r * 0.14,
                                      cols[3], stroke="#000000", sw=0, alpha=0.55))
        elif kind == "dead":
            angles = (20, 78, 145, 208, 270, 332)
            for i, deg in enumerate(angles):
                a = math.radians(deg + tone * 13)
                mx = cx + math.cos(a) * r * 0.46 + math.sin(a * 2.0) * r * 0.12
                my = cy + math.sin(a) * r * 0.46
                ex = cx + math.cos(a + 0.18 * (1 if i % 2 else -1)) * r * 0.86
                ey = cy + math.sin(a) * r * 0.82
                self.add(self.line(cx, cy, mx, my, BARK_DK, 5))
                self.add(self.line(mx, my, ex, ey, BARK_DK, 3.5))
                tx = mx + (ex - mx) * 0.45 + math.cos(a + 1.2) * r * 0.16
                ty = my + (ey - my) * 0.45 + math.sin(a + 1.2) * r * 0.16
                self.add(self.line(mx + (ex - mx) * 0.45, my + (ey - my) * 0.45, tx, ty, BARK, 2))
            for _ in range(5):
                a = math.radians(self.vis.uniform(0, 360))
                L = r * self.vis.uniform(0.5, 0.8)
                mx, my = cx + math.cos(a) * L * 0.5, cy + math.sin(a) * L * 0.5
                ex, ey = cx + math.cos(a + self.vis.uniform(-0.3, 0.3)) * L, cy + math.sin(a) * L * 0.9
                self.add(self.line(cx, cy, mx, my, BARK_DK, 3.5, 0.9))
                self.add(self.line(mx, my, ex, ey, BARK_DK, 2.5, 0.9))
                fx, fy = mx + (ex - mx) * 0.5, my + (ey - my) * 0.5 + self.vis.uniform(-4, 4)
                self.add(self.line(fx, fy, fx + math.cos(a + 1.0) * r * 0.2,
                                   fy + math.sin(a + 1.0) * r * 0.2, BARK, 1.5, 0.8))
            for _ in range(5):
                a = self.vis.uniform(0, math.tau)
                self.add(self.ellipse(cx + math.cos(a) * r * 0.5 - 3, cy + math.sin(a) * r * 0.5 - 2,
                                      6, 4, "#3f3224", stroke="#000000", sw=0, alpha=0.6))
            self.add(self.ellipse(cx - r * 0.25, cy - r * 0.25, r * 0.5, r * 0.5,
                                  BARK, stroke=BARK_DK, sw=2))
            self.add(self.outline(cx - r * 0.13, cy - r * 0.13, r * 0.26, r * 0.26,
                                  BARK_LT, 1, 0.7, ell=True))
        else:
            if kind == "birch":
                cols = BIRCH_PALETTE
                trunk_col = "#d8d2bd"
            else:
                cols = OAK_PALETTES[tone % len(OAK_PALETTES)]
                trunk_col = BARK
            self.add(self.ellipse(cx - r, cy - r, 2 * r, 2 * r, cols[0], stroke=LEAF_DK or "#0a160e", sw=2))
            clumps = 3 if simple else 5
            for i in range(clumps):
                a = math.tau * i / clumps + (tone * 0.7) + self.deco.uniform(-0.25, 0.25)
                dist = r * (0.4 if not simple else 0.3)
                br = r * (0.46 if simple else 0.5) * self.deco.uniform(0.88, 1.12)
                bx = cx + math.cos(a) * dist - br
                by = cy + math.sin(a) * dist - br
                self.add(self.ellipse(bx, by, 2 * br, 2 * br, cols[1],
                                      stroke=cols[0], sw=2))
            if not simple:
                for i in range(2):
                    a = self.deco.uniform(0, math.tau)
                    br = r * self.deco.uniform(0.18, 0.28)
                    bx = cx + math.cos(a) * r * 0.34 - br
                    by = cy + math.sin(a) * r * 0.34 - br
                    self.add(self.ellipse(bx, by, 2 * br, 2 * br, cols[2],
                                          stroke="#000000", sw=0, alpha=0.75))
                br = r * 0.2
                self.add(self.ellipse(cx - br * 0.4, cy - br * 0.4, 2 * br, 2 * br,
                                      cols[3], stroke="#000000", sw=0, alpha=0.65))
            self.add(self.outline(cx - r * 0.98, cy - r * 0.98, 1.96 * r, 1.96 * r,
                                  cols[0], 2, 0.7, ell=True))
            for _ in range(4 if simple else 9):
                a = self.vis.uniform(0, math.tau)
                d = r * self.vis.uniform(0.2, 0.85)
                sr = r * self.vis.uniform(0.05, 0.1)
                lit = cols[3] if math.cos(a + 0.8) > 0 else cols[1]
                self.add(self.ellipse(cx + math.cos(a) * d - sr, cy + math.sin(a) * d - sr * 0.8,
                                      2 * sr, 1.6 * sr, lit, stroke="#000000", sw=0,
                                      alpha=0.55))
            self.add(self.ellipse(cx - r * 0.22, cy - r * 0.22, r * 0.44, r * 0.44,
                                  trunk_col, stroke=BARK_DK, sw=2))
            self.add(self.outline(cx - r * 0.11, cy - r * 0.11, r * 0.22, r * 0.22,
                                  shade(trunk_col, -0.35), 1, 0.8, ell=True))
        if collide:
            half = r * (0.5 if kind == "pine" else 0.58)
            self.wall(cx - half, cy - half, cx + half, cy - half)
            self.wall(cx + half, cy - half, cx + half, cy + half)
            self.wall(cx + half, cy + half, cx - half, cy + half)
            self.wall(cx - half, cy + half, cx - half, cy - half)

    def bush(self, cx, cy, r=16, tone=0):
        cols = OAK_PALETTES[tone % len(OAK_PALETTES)]
        self.add(self.ellipse(cx - r + 3, cy - r * 0.8 + 4, 2 * r, 1.7 * r, "#000000",
                              stroke="#000000", sw=0, alpha=0.25))
        self.add(self.ellipse(cx - r, cy - r * 0.85, 2 * r, 1.7 * r, cols[1],
                              stroke=cols[0], sw=2))
        self.add(self.ellipse(cx - r * 0.75, cy - r * 0.9, r * 1.1, r * 0.95, cols[2],
                              stroke="#000000", sw=0, alpha=0.8))
        self.add(self.ellipse(cx + r * 0.1, cy - r * 0.3, r * 0.7, r * 0.55, cols[3],
                              stroke="#000000", sw=0, alpha=0.55))
        self.add(self.outline(cx - r, cy - r * 0.85, 2 * r, 1.7 * r, cols[0], 2, 0.6, ell=True))
        for _ in range(4):
            a = self.vis.uniform(0, math.tau)
            d = r * self.vis.uniform(0.2, 0.7)
            sr = max(1.5, r * self.vis.uniform(0.08, 0.14))
            self.add(self.ellipse(cx + math.cos(a) * d - sr, cy - r * 0.1 + math.sin(a) * d * 0.6 - sr * 0.7,
                                  2 * sr, 1.4 * sr, cols[3], stroke="#000000", sw=0, alpha=0.5))

    def rock(self, cx, cy, r=24, tone=0, collide=False):
        cols = [("#5c574e", "#3a3632", "#8a8377"), ("#4a4f48", "#2c302b", "#73796d"),
                ("#635b50", "#3c352d", "#958b7c")][tone % 3]
        pts = []
        n = 7
        for i in range(n):
            a = math.tau * i / n + 0.3
            rad = r * (0.8 + 0.25 * math.sin(i * 2.3 + tone))
            pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad * 0.82))
        self.add(self.polygon([(px + 4, py + 5) for px, py in pts], "#000000", alpha=0.28))
        self.add(self.polygon(pts, cols[0], stroke=cols[1], sw=2))
        self.add(self.polygon([(cx - r * 0.35, cy - r * 0.25), (cx + r * 0.1, cy - r * 0.42),
                               (cx + r * 0.35, cy - r * 0.1), (cx - r * 0.05, cy - r * 0.05)],
                              cols[2], alpha=0.35, stroke=cols[2], sw=1))
        self.add(self.line(cx - r * 0.2, cy + r * 0.1, cx + r * 0.3, cy + r * 0.35, "#000000", 2, 0.35))
        if collide:
            half = r * 0.62
            self.wall(cx - half, cy - half, cx + half, cy - half)
            self.wall(cx + half, cy - half, cx + half, cy + half)
            self.wall(cx + half, cy + half, cx - half, cy + half)
            self.wall(cx - half, cy + half, cx - half, cy - half)

    def tuft(self, cx, cy, tone=0):
        col = ("#4f6f38", "#3c5a2c", "#66824a")[tone % 3]
        self.add(self.line(cx, cy, cx - 5, cy - 9, col, 1, 0.8))
        self.add(self.line(cx, cy, cx + 2, cy - 11, col, 1, 0.8))
        self.add(self.line(cx, cy, cx + 7, cy - 7, col, 1, 0.7))

    def flower(self, cx, cy, color="#d8c46a"):
        self.add(self.ellipse(cx - 4, cy - 4, 8, 8, color, stroke="#2a2a1a", sw=0, alpha=0.9))
        self.add(self.ellipse(cx - 1.5, cy - 1.5, 3, 3, "#fff2b0", stroke="#000000", sw=0))

    def mushroom(self, cx, cy, cap="#c4584d", glow=None):
        self.add(self.rect(cx - 2, cy, 4, 9, "#d8d0bd", stroke="#6a6254", sw=1))
        self.add(self.ellipse(cx - 8, cy - 5, 16, 10, cap, stroke=shade(cap, -0.45), sw=1))
        self.add(self.ellipse(cx - 3, cy - 3, 3, 2, "#f6e7d2", stroke="#000000", sw=0, alpha=0.85))
        if glow:
            self.add(self.ellipse(cx - 12, cy - 9, 24, 18, glow, stroke="#000000", sw=0, alpha=0.16))

    def scatter_tufts(self, area, count, paths=(), path_clear=42, avoid=(), seed_shift=0):
        x0, y0, x1, y1 = area
        placed = 0
        tries = 0
        while placed < count and tries < count * 20:
            tries += 1
            x = self.deco.uniform(x0, x1)
            y = self.deco.uniform(y0, y1)
            if any(polyline_dist(x, y, p) < path_clear for p in paths):
                continue
            if any(ax <= x <= ax + aw and ay <= y <= ay + ah for ax, ay, aw, ah in avoid):
                continue
            if placed % 4 == 0:
                self.flower(x, y, ("#d8c46a", "#c9d8ff", "#e8b6d0")[(placed + seed_shift) % 3])
            else:
                self.tuft(x, y, placed + seed_shift)
            placed += 1

    def scatter_trees(self, area, count, paths=(), path_clear=95, clearings=(), avoid=(),
                      rmin=26, rmax=44, collide_prob=0.2, kinds=("oak",),
                      tones=(0, 1, 2, 3), margin=36):
        x0, y0, x1, y1 = area
        placed = 0
        tries = 0
        while placed < count and tries < count * 50:
            tries += 1
            x = self.deco.uniform(x0 + margin, x1 - margin)
            y = self.deco.uniform(y0 + margin, y1 - margin)
            if any(polyline_dist(x, y, p) < path_clear for p in paths):
                continue
            if any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1.0 for cx, cy, rx, ry in clearings):
                continue
            if any(ax <= x <= ax + aw and ay <= y <= ay + ah for ax, ay, aw, ah in avoid):
                continue
            r = self.deco.uniform(rmin, rmax)
            if any(math.hypot(x - tx, y - ty) < tr + r + 12 for tx, ty, tr in self.tree_spots):
                continue
            kind = self.deco.choice(kinds)
            collide = self.deco.random() < collide_prob and x0 + 80 < x < x1 - 80 and y0 + 80 < y < y1 - 80
            self.tree(x, y, r, collide=collide, kind=kind, tone=self.deco.choice(tones))
            placed += 1
        return placed

    def border_woods(self, gaps, margin=44, rmin=32, rmax=50,
                     kinds=("oak", "oak", "pine", "birch"), skip=72):
        W, H = self.width, self.height

        def blocked(side, pos):
            return any(a - skip <= pos <= b + skip for a, b in gaps.get(side, []))

        sides = [
            ("north", W, lambda p, off: (p, -8 + off)),
            ("south", W, lambda p, off: (p, H + 8 - off)),
            ("west", H, lambda p, off: (-8 + off, p)),
            ("east", H, lambda p, off: (W + 8 - off, p)),
        ]
        for side, length, place in sides:
            for row, step in enumerate((150, 320)):
                pos = 30 + row * 70
                while pos < length - 10:
                    if not blocked(side, pos):
                        off = self.deco.uniform(22, margin + 30) if row == 0 else self.deco.uniform(margin + 45, margin + 105)
                        r = self.deco.uniform(rmin, rmax)
                        x, y = place(pos + self.deco.uniform(-24, 24), off)
                        if not any(math.hypot(x - tx, y - ty) < (tr + r) * 0.55 for tx, ty, tr in self.tree_spots):
                            self.tree(x, y, r, collide=False, kind=self.deco.choice(kinds),
                                      tone=self.deco.randrange(4), simple=True)
                    pos += step * self.deco.uniform(0.82, 1.18)

    # -- structures / props -------------------------------------------------
    def signpost(self, cx, cy, lines, w=200, board_h=24, post_h=34):
        self.add(self.ellipse(cx - 14, cy + post_h - 6, 38, 20, "#000000", stroke="#000000",
                              sw=0, alpha=0.3))
        self.add(self.line(cx, cy - post_h, cx, cy + post_h, BARK_DK, 7))
        self.add(self.line(cx - 2, cy - post_h, cx - 2, cy + post_h, BARK_LT, 2, 0.5))
        y = cy - post_h - 4
        for i, text in enumerate(lines):
            bx = cx - w / 2 + (i % 2) * 10 - 5
            self.add(self.rect(bx, y, w, board_h, WOOD, stroke=WOOD_LINE, sw=2))
            self.add(self.line(bx + 2, y + 3, bx + w - 2, y + 3, "#8a613a", 1, 0.5))
            self.add(self.label(text, bx + 6, y + 3, w - 12, board_h - 6, fs=11, tc="#24170c"))
            y += board_h + 3

    def crate(self, x, y, w, h):
        self.add(self.ellipse(x + 3, y + 4, w, h, "#000000", stroke="#000000", sw=0, alpha=0.3))
        self.add(self.rect(x, y, w, h, "#7a5530", stroke=WOOD_LINE, sw=2))
        self.add(self.outline(x + 4, y + 4, w - 8, h - 8, "#4a3018", 2, 0.9))
        self.add(self.line(x + 4, y + 4, x + w - 4, y + h - 4, "#4a3018", 2))
        self.add(self.line(x + w - 4, y + 4, x + 4, y + h - 4, "#4a3018", 2))

    def barrel(self, cx, cy, d=30):
        self.add(self.ellipse(cx - d / 2 + 3, cy - d / 2 + 4, d, d, "#000000",
                              stroke="#000000", sw=0, alpha=0.3))
        self.add(self.ellipse(cx - d / 2, cy - d / 2, d, d, WOOD, stroke="#20242a", sw=3))
        self.add(self.outline(cx - d / 2 + 5, cy - d / 2 + 5, d - 10, d - 10, "#20242a", 2, 0.9, ell=True))
        self.add(self.ellipse(cx - 2, cy - 2, 4, 4, WOOD_LINE, stroke="#000000", sw=0))

    def sack(self, cx, cy, r=14, color="#b7a27a"):
        self.add(self.ellipse(cx - r + 2, cy - r * 0.8 + 3, 2 * r, 1.7 * r, "#000000",
                              stroke="#000000", sw=0, alpha=0.28))
        self.add(self.ellipse(cx - r, cy - r * 0.85, 2 * r, 1.7 * r, color, stroke=shade(color, -0.45), sw=2))
        self.add(self.ellipse(cx - r * 0.3, cy - r * 0.55, r * 0.7, r * 0.45, shade(color, 0.25),
                              stroke="#000000", sw=0, alpha=0.6))

    def campfire(self, cx, cy, lit=True):
        self.add(self.ellipse(cx - 28, cy - 28, 56, 56, "#2a1e12", stroke="#000000", sw=0, alpha=0.5))
        for i in range(8):
            a = math.tau * i / 8
            self.add(self.ellipse(cx + math.cos(a) * 22 - 6, cy + math.sin(a) * 22 - 5, 12, 10,
                                  "#77706a", stroke="#2e2a25", sw=1))
        self.add(self.line(cx - 16, cy - 10, cx + 16, cy + 12, BARK_DK, 5))
        self.add(self.line(cx - 16, cy + 10, cx + 16, cy - 12, BARK, 5))
        if lit:
            for d, c in ((22, "#ff5a1f"), (14, "#ff9b2e"), (7, "#ffe08a")):
                self.add(self.ellipse(cx - d / 2, cy - d / 2 - 2, d, d, c, stroke="#000000", sw=0, alpha=0.9))
            self.add_light(cx, cy, 26, 12, "#ff9b40", anim="torch", alpha=0.55, speed=3, intensity=3)
        self.caption("Campfire" if lit else "Cold fire pit", cx - 38, cy + 30, 80)

    def cart_wreck(self, cx, cy):
        self.add(self.ellipse(cx - 78, cy - 44, 160, 96, "#000000", stroke="#000000", sw=0, alpha=0.32))
        self.add(self.rect(cx - 70, cy - 34, 140, 68, WOOD, stroke=WOOD_LINE, sw=3, rotation=-6))
        self.add(self.rect(cx - 58, cy - 22, 116, 44, "#5b381d", stroke=WOOD_LINE, sw=1, alpha=0.75, rotation=-6))
        for off in (-36, -12, 12, 36):
            self.add(self.line(cx + off - 4, cy - 18, cx + off + 2, cy + 20, WOOD_LINE, 2, 0.55))
        for wx, broken in ((cx - 66, False), (cx + 58, True)):
            self.add(self.ellipse(wx - 18, cy + 22, 36, 36, "#3a2b1c", stroke=WOOD_LINE, sw=3))
            self.add(self.outline(wx - 12, cy + 28, 24, 24, "#8a613a", 2, 0.75, ell=True))
            if broken:
                self.add(self.line(wx - 14, cy + 54, wx + 8, cy + 74, WOOD, 5))
                self.add(self.line(wx + 6, cy + 52, wx + 24, cy + 64, WOOD, 4))
        self.add(self.line(cx - 72, cy - 26, cx - 110, cy - 2, WOOD_DK, 6))
        self.add(self.line(cx + 72, cy - 20, cx + 104, cy - 44, WOOD_DK, 5, 0.7))
        self.caption("Wrecked cart", cx - 55, cy + 78, 120)

    def bone_pile(self, cx, cy, r=18):
        for i in range(3):
            self.add(self.line(cx - r * 0.6, cy + i * 4 - 4, cx + r * 0.6, cy + i * 3 - 8,
                               BONE, 3, 0.95))
        self.add(self.ellipse(cx - 9, cy - 10, 18, 15, BONE, stroke="#7a7365", sw=1))
        self.add(self.ellipse(cx - 4, cy - 5, 3, 3, "#2a2622", stroke="#000000", sw=0))
        self.add(self.ellipse(cx + 2, cy - 5, 3, 3, "#2a2622", stroke="#000000", sw=0))

    def pawprints(self, pts, color="#2a2620", alpha=0.55):
        for i, (x, y) in enumerate(pts):
            self.add(self.ellipse(x - 5, y - 4, 10, 8, color, stroke="#000000", sw=0, alpha=alpha))
            for dx in (-5, 0, 5):
                self.add(self.ellipse(x + dx - 2, y - 9, 4, 4, color, stroke="#000000", sw=0, alpha=alpha))

    def cocoon(self, cx, cy, w=44, h=74, alive=False, tone="#cfc9bb"):
        self.add(self.ellipse(cx - w / 2 + 5, cy - h / 2 + 8, w, h, "#000000",
                              stroke="#000000", sw=0, alpha=0.32))
        self.add(self.ellipse(cx - w / 2, cy - h / 2, w, h, tone, stroke="#7f7a6d", sw=2))
        for i in range(1, 4):
            yy = cy - h / 2 + h * i / 4
            self.add(self.line(cx - w * 0.38, yy - 5, cx + w * 0.38, yy + 5, "#9a9485", 1, 0.75))
        for i in range(2):
            xx = cx - w * 0.18 + i * w * 0.34
            self.add(self.line(xx, cy - h * 0.36, xx + (6 if i else -6), cy + h * 0.36, "#9a9485", 1, 0.55))
        if alive:
            self.add(self.ellipse(cx - w * 0.18, cy - h * 0.3, w * 0.36, h * 0.22, "#e3d3bd",
                                  stroke="#8a7c66", sw=1, alpha=0.9))
            self.add(self.line(cx - 4, cy - h * 0.22, cx, cy - h * 0.18, "#5a4a3a", 1, 0.8))
            self.add(self.line(cx + 4, cy - h * 0.22, cx, cy - h * 0.18, "#5a4a3a", 1, 0.8))
        self.add(self.line(cx - w * 0.15, cy + h * 0.38, cx - w * 0.25, cy + h * 0.62, "#bdb7a8", 2, 0.85))
        self.add(self.line(cx + w * 0.15, cy + h * 0.38, cx + w * 0.25, cy + h * 0.62, "#bdb7a8", 2, 0.85))

    def spider_icon(self, cx, cy, s=1.0, color="#241c26"):
        self.add(self.ellipse(cx - 11 * s, cy - 9 * s, 22 * s, 20 * s, color, stroke="#0c090d", sw=1))
        self.add(self.ellipse(cx - 6 * s, cy - 17 * s, 12 * s, 11 * s, shade(color, -0.15),
                              stroke="#0c090d", sw=1))
        for side in (-1, 1):
            for i, (dx, dy) in enumerate(((22, -18), (26, -4), (22, 10), (14, 20))):
                kx, ky = cx + side * dx * s * 0.55, cy + dy * s * 0.55 - 6 * s
                ex, ey = cx + side * dx * s, cy + dy * s
                self.add(self.line(cx + side * 6 * s, cy - 2 * s, kx, ky, color, 2.2 * s, 0.95))
                self.add(self.line(kx, ky, ex, ey, color, 1.8 * s, 0.95))
        self.add(self.ellipse(cx - 3.5 * s, cy - 14 * s, 2.4 * s, 2.4 * s, "#ff6a5a", stroke="#000000", sw=0, alpha=0.9))
        self.add(self.ellipse(cx + 1.4 * s, cy - 14 * s, 2.4 * s, 2.4 * s, "#ff6a5a", stroke="#000000", sw=0, alpha=0.9))

    def web_cluster(self, cx, cy, r=60, strands=10, alpha=0.5):
        spokes = []
        for i in range(strands):
            a = math.tau * i / strands + 0.2
            rr = r * self.deco.uniform(0.82, 1.08)
            ex, ey = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.85
            spokes.append((ex, ey))
            self.add(self.line(cx, cy, ex, ey, WEB, 1.5, alpha))
        for mult in (0.42, 0.7):
            pts = [(cx + (ex - cx) * mult, cy + (ey - cy) * mult) for ex, ey in spokes]
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                inward = 0.92
                mx, my = cx + (mx - cx) * inward, cy + (my - cy) * inward
                self.add(self.line(x1, y1, mx, my, WEB, 1.2, alpha * 0.8))
                self.add(self.line(mx, my, x2, y2, WEB, 1.2, alpha * 0.8))
        self.add(self.ellipse(cx - 4, cy - 4, 8, 8, WEB, stroke="#000000", sw=0, alpha=alpha + 0.15))

    def web_band(self, x1, y1, x2, y2, sag=22, rungs=5, alpha=0.55):
        ax, ay, bx, by = x1, y1, x2, y2
        self.add(self.line(ax, ay, bx, by, WEB, 2, alpha))
        for i in range(1, rungs + 1):
            t = i / (rungs + 1)
            px = ax + (bx - ax) * t
            py = ay + (by - ay) * t + sag * math.sin(math.pi * t)
            self.add(self.line(px, ay - 16 + (by - ay) * t * 0.0, px, py, WEB, 1.3, alpha * 0.85))
            self.add(self.line(px, py, px, ay + (by - ay) * t, WEB, 1.3, alpha * 0.55))
        mx, my = (ax + bx) / 2, (ay + by) / 2
        self.add(self.line(mx - 14, my - 6, mx + 10, my + sag * 0.45, WEB, 2, alpha * 0.7))
        self.add(self.line(mx + 14, my - 6, mx - 10, my + sag * 0.45, WEB, 2, alpha * 0.7))

    def standing_stone(self, cx, cy, rx=26, ry=34, glyph=None, color=GOLD, flags=None,
                        caption_text=None, collide=True):
        pts = []
        for i in range(8):
            a = math.tau * i / 8 + 0.2
            rr = 1.0 + 0.12 * math.sin(i * 2.1 + cx)
            pts.append((cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr))
        self.add(self.polygon([(px + 4, py + 6) for px, py in pts], "#000000", alpha=0.32))
        stone = self.add(self.polygon(pts, "#66625a", stroke=STONE_DK, sw=3))
        if flags:
            stone["flags"][SCOPE] = dict(flags)
        self.add(self.outline(cx - rx * 0.62, cy - ry * 0.62, rx * 1.24, ry * 1.24,
                              STONE_HI, 2, 0.45, ell=True))
        self.add(self.ellipse(cx - rx * 0.75, cy + ry * 0.3, rx * 0.7, ry * 0.45, MOSS,
                              stroke="#000000", sw=0, alpha=0.55))
        if glyph:
            gl = self.add(self.label(glyph, cx - rx * 0.6, cy - ry * 0.5, rx * 1.2, ry,
                                     fs=max(18, int(ry * 0.8)), tc=color))
            if flags:
                gl["flags"][SCOPE] = dict(flags)
        if caption_text:
            self.caption(caption_text, cx - 60, cy + ry + 4, 120)
        if collide:
            half = rx * 0.7
            self.wall(cx - half, cy - half, cx + half, cy - half)
            self.wall(cx + half, cy - half, cx + half, cy + half)
            self.wall(cx + half, cy + half, cx - half, cy + half)
            self.wall(cx - half, cy + half, cx - half, cy - half)

    def lantern_post(self, cx, cy, lantern_id, order):
        name = LANTERN_NAMES[lantern_id]
        glyph = LANTERN_GLYPHS[lantern_id]
        color = LANTERN_COLORS[lantern_id]
        flags = {"puzzle": PUZZLE_ID, "lantern": lantern_id, "name": name, "order": order}
        self.add(self.ellipse(cx - 40, cy - 34, 84, 76, "#000000", stroke="#000000", sw=0, alpha=0.32))
        base = self.add(self.ellipse(cx - 36, cy - 36, 72, 72, "#2b2a27", stroke=INK, sw=3))
        base["flags"][SCOPE] = dict(flags)
        ring = self.add(self.ellipse(cx - 27, cy - 27, 54, 54, "#171614", stroke=color, sw=3, alpha=0.95))
        ring["flags"][SCOPE] = dict(flags)
        glow = self.add(self.ellipse(cx - 19, cy - 19, 38, 38, color, stroke=color, sw=1, alpha=0.34))
        glow["flags"][SCOPE] = dict(flags)
        mark = self.add(self.label(glyph, cx - 22, cy - 20, 44, 40, fs=30, tc=color))
        mark["flags"][SCOPE] = dict(flags)
        self.caption(f"{name} lantern", cx - 60, cy + 40, 120)
        self.add_light(cx, cy, 34, 11, color, anim="pulse", alpha=0.42, speed=2, intensity=2)

    def brazier(self, cx, cy):
        self.add(self.ellipse(cx - 24, cy - 22, 54, 48, "#000000", stroke="#000000", sw=0, alpha=0.32))
        self.add(self.ellipse(cx - 20, cy - 20, 40, 40, "#35322e", stroke=INK, sw=3))
        self.add(self.ellipse(cx - 13, cy - 13, 26, 26, "#ff7a2a", stroke="#5a2400", sw=1, alpha=0.95))
        self.add(self.ellipse(cx - 7, cy - 8, 14, 14, "#ffe08a", stroke="#000000", sw=0, alpha=0.95))
        self.add_light(cx, cy, 26, 10, "#ffb86b", anim="torch", alpha=0.45, speed=3, intensity=3)

    # -- notes / labels -----------------------------------------------------
    def gm_note(self, note):
        text = f"{note['title']}\n\n{note['read']}\n\nGM: {note['gm']}"
        w = note.get("w", 620)
        h = note.get("h") or note_height(text)
        d = None
        # Build with the same defaults as the other helpers.
        d = self.drawing(shape_rect(w, h), note["x"], note["y"], text, "#0d0c0b", 0.94,
                         "#b28cff", 2, 11, "#e8dcc0", True)
        d["flags"][SCOPE] = {"gmNote": True, "room": note["key"], "part": PART}
        note["w"] = w
        note["h"] = h
        self.room_notes.append(note)
        self.add(d)
        return d

    def hidden_note(self, text, x, y, w, h, color="#ff9a9a", flags=None, fs=12):
        d = self.label(text, x, y, w, h, fs=fs, tc=color, hidden=True)
        d["flags"][SCOPE] = flags or {"gmOnly": True}
        self.add(d)
        return d

    # -- scene document -----------------------------------------------------
    def finish(self, description, trail, extra=None, stats_time=1766100000000):
        for i, d in enumerate(self.drawings):
            d["sort"] = i
            d["z"] = i
        flags_scope = {
            "part": PART,
            "version": 1,
            "description": description,
            "roomNotes": self.room_notes,
            "forestTrail": trail,
        }
        if extra:
            flags_scope.update(extra)
        return {
            "name": self.name,
            "active": False, "navigation": True, "navOrder": self.nav_order, "navName": "",
            "background": {"src": None, "scaleX": 1, "scaleY": 1, "offsetX": 0, "offsetY": 0,
                           "rotation": 0, "tint": None},
            "foregroundElevation": 20, "foreground": None, "thumb": None,
            "width": self.width, "height": self.height, "padding": 0,
            "initial": self.initial,
            "backgroundColor": self.backgroundColor,
            "grid": {"type": 1, "size": 100, "color": "#000000", "alpha": 0.3,
                     "distance": 5, "units": "ft"},
            "tokenVision": True,
            "fog": {"exploration": True, "overlay": None,
                    "colors": {"explored": None, "unexplored": None}},
            "environment": self.environment,
            "drawings": self.drawings, "tokens": [], "lights": self.lights, "notes": [],
            "sounds": [], "templates": [], "tiles": [], "walls": self.walls,
            "playlist": None, "playlistSound": None,
            "journal": None, "journalEntryPage": None, "folder": None, "sort": 0,
            "ownership": {"default": 0},
            "flags": {SCOPE: flags_scope},
            "_stats": {
                "systemId": "pf2e", "systemVersion": "6.0.0", "coreVersion": "12.331",
                "createdTime": stats_time, "modifiedTime": stats_time,
                "lastModifiedBy": "GM00000000000000"
            }
        }


def shade(c, f):
    c = c.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (int(v + (255 - v) * f) for v in (r, g, b))
    else:
        r, g, b = (int(v * (1 + f)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def trail(stage_id, order, goal, read, gm, prev="", nxt="", prev_label="", next_label=""):
    return {
        "part": PART,
        "id": stage_id,
        "order": order,
        "total": 5,
        "title": SCENE_NAMES[stage_id].split(" — ", 1)[1],
        "sceneName": SCENE_NAMES[stage_id],
        "subtitle": f"Mournwatch Wood — Stage {order} of 5",
        "goal": goal,
        "read": read,
        "gm": gm,
        "prev": prev,
        "next": nxt,
        "prevLabel": prev_label,
        "nextLabel": next_label,
    }


# ===========================================================================
# Scene 1 — The Hunter's Gate
# ===========================================================================
def build_hunters_gate():
    b = SceneBuilder(201, "hunters-gate", 2200, 1600, nav_order=10)
    b.environment = env(0.4, 0.42, "#ffd2a8", moon_hue=0.7)
    b.initial = {"x": 1080, "y": 1120, "scale": 0.47}
    W, H = b.width, b.height
    gaps = {"south": [(1000, 1200)], "north": [(460, 580)]}
    b.fill_ground()

    main_path = [(1100, 1600), (1100, 1430), (1100, 1340), (1070, 1230), (950, 1120),
                 (940, 980), (1020, 830), (900, 690), (720, 570), (600, 430),
                 (520, 250), (520, 0)]
    branch = [(960, 1140), (760, 1180), (560, 1150), (430, 1110)]
    b.clearing(1080, 1280, 560, 320, base=GRASS, mid=GRASS_LT)
    b.clearing(900, 900, 330, 230, alpha=0.75)
    b.clearing(600, 480, 280, 240, alpha=0.6)
    b.path(main_path, 58, center=DIRT_LT)
    b.path(branch, 32)

    # Ground tufts / flowers
    b.scatter_tufts((80, 80, 2120, 1400), 130, paths=[main_path, branch], path_clear=48,
                    avoid=[(300, 1010, 320, 280), (940, 1440, 320, 120)])
    b.border_woods(gaps, kinds=("oak", "oak", "pine", "birch"))

    # Wrecked cart / camp / crates west of the fork
    b.cart_wreck(420, 1090)
    b.crate(560, 1120, 46, 42)
    b.crate(605, 1138, 34, 32)
    b.barrel(520, 1210)
    b.sack(365, 1180, 15)
    b.campfire(640, 1060, lit=True)
    b.bush(300, 1040, 20, 1)
    b.bush(330, 1250, 18, 2)
    b.hidden_note("SNARE (hidden, DC 15 Perception): 1d6 piercing + grabbed (Escape DC 14; Thieves' Tools DC 13 to disable).",
                  470, 1262, 330, 42, flags={"hazard": "hunters-snare", "part": PART})

    # Wolf den signs (east thicket)
    b.bone_pile(1670, 780)
    b.bone_pile(1770, 880)
    b.bone_pile(1560, 900)
    for x, y in ((1330, 980), (1430, 900), (1520, 840), (1620, 800)):
        b.bush(x, y, 18, (x + y) % 4)
    b.pawprints([(1400, 1030), (1480, 970), (1560, 920), (1630, 860)], alpha=0.45)
    b.hidden_note("WOLF PACK: 2 wolves (Wolf, CR 1/4) shadow the party from the eastern thicket.\n"
                  "DC 16 Perception spots eyes; DC 14 Survival reads tracks. Fire/Intimidation DC 15 drives them off.",
                  1420, 1020, 360, 58, color="#ff9a9a",
                  flags={"encounter": "wolves", "part": PART})

    # Signpost + boundary stone
    b.signpost(1180, 1310, ["Warden's Walk — North", "Greymark — 9 miles"], w=210)
    b.standing_stone(1305, 1230, rx=20, ry=28, glyph="❖", color="#e8dcc0",
                     caption_text="Boundary stone", collide=True)
    b.hidden_note("WOLF LOOT (if driven off): torn satchel near den — 2 potions of healing, 12 sp, silver locket (2 gp).\n"
                  "CART LOOT: 2 days' rations, 50 ft rope, strongbox (Thieves' Tools DC 15, 12 gp).",
                  1320, 1120, 360, 52, color="#ffd27f",
                  flags={"loot": True, "part": PART})

    # Hunter's Gate across the south clearing (y = 1460)
    gate_flags = {SCOPE: {"gate": "hunters-gate", "name": "The Hunter's Gate", "part": PART}}
    b.stone_wall(0, 1460, 958, 1460, thick=20, flags=gate_flags)
    b.stone_wall(1242, 1460, 2200, 1460, thick=20, flags=gate_flags)
    for px in (938, 1218):
        b.add(b.ellipse(px - 26, 1436, 52, 52, "#000000", stroke="#000000", sw=0, alpha=0.3))
        b.add(b.rect(px, 1434, 44, 54, STONE, stroke=INK, sw=3))
        b.add(b.outline(px + 5, 1439, 34, 44, STONE_HI, 2, 0.65))
        b.add(b.ellipse(px + 8, 1448, 28, 16, "#4d6a34", stroke="#26361b", sw=1, alpha=0.75))
    b.add(b.plaque("Hunter's Gate", 985, 1500, 230, 38))
    b.add(b.label("To Castle Mournwatch ↓", 1000, 1552, 200, 22, fs=13, tc="#e8dcc0"))
    b.add(b.label("↑ Warden's Walk", 512, 36, 190, 22, fs=13, tc="#e8dcc0"))

    # Scatter interior trees
    b.scatter_trees((60, 60, 2140, 1380), 44, paths=[main_path, branch], path_clear=100,
                    clearings=[(1100, 1290, 520, 290), (900, 900, 300, 210), (600, 480, 250, 215)],
                    avoid=[(280, 1000, 420, 290), (1300, 700, 480, 380)],
                    rmin=26, rmax=44, collide_prob=0.28,
                    kinds=("oak", "oak", "pine", "birch"), tones=(0, 1, 2, 3))

    # Minor atmosphere lights
    b.add_light(1095, 1460, 20, 6, "#ffb86b", anim="torch", alpha=0.32, speed=3, intensity=2)
    b.add_light(1660, 800, 16, 4, "#ff8a6a", anim="pulse", alpha=0.22, speed=3, intensity=2)
    b.add_light(520, 200, 12, 3, "#cfe4ff", anim="pulse", alpha=0.2, speed=2, intensity=1.5)

    # Boundary walls
    b.boundary_walls(gaps)

    # GM notes
    b.gm_note({
        "key": "hunters-gate", "title": "Part 2 — Mournwatch Wood: The Hunter's Gate",
        "read": "The trees close in behind you. A ruined stone gateway marks the edge of the Mournwatch estate; beyond it an overgrown hunter's path winds north beneath ancient oaks. Dusk is falling, and something moves in the thicket east of the wrecked cart.",
        "gm": "PART 2 INTRO: After escaping Castle Mournwatch through the Entrance Hall's south door with the Sentient Spellbook they were sent to steal for the Grand Wizard of Shadowfen in return for potions of transformation, the party flees into the old Mournwatch Wood. The spellbook has wiped their memory of the castle, so they do not remember how they got in. The castle alarm has roused a hunting party behind them; safety lies north along the ancient Warden's Walk through five clearings to the Warden's Gate and the Wayfarer's Road. Run the scenes in order: Hunter's Gate → Broken Bridge → Tangled Hollow → Lantern Glade → Warden's Gate. The Forest Trail macro tracks progress; the Lantern Glade macro runs the lantern puzzle in scene 4. South gate returns to Castle Mournwatch; north trail exits to The Broken Bridge.",
        "x": 56, "y": 52, "w": 620
    })
    b.gm_note({
        "key": "hunters-gate-wolves", "title": "Encounter — Wolves of the Thicket",
        "read": "A cold wind stirs the brush; paw prints and old bones litter the eastern thicket.",
        "gm": "2 wolves (Wolf, CR 1/4; add a third for 5 PCs) den in the eastern thicket and shadow the party from the trees. They strike when the party passes the wrecked cart, or at nightfall if the party camps. Stealth for initiative. DC 16 Perception spots eyes in the brush; DC 14 Survival reads the tracks first and prevents the pack from flanking. A held torch or fire forces DC 15 Wisdom saves to hold them off; a successful DC 15 Intimidation check drives them off for 1 minute. If driven off, they abandon a torn satchel by the den: 2 potions of healing, 12 sp, and a silver locket worth 2 gp.",
        "x": 1500, "y": 1180, "w": 620
    })
    b.gm_note({
        "key": "hunters-gate-hazard", "title": "Hazard, Loot & Clues",
        "read": "The wrecked cart spilled its cargo across the side path; a rough signpost points north.",
        "gm": "SNARE: hidden in the grass beside the cart path (DC 15 Perception to spot). A creature that steps on it takes 1d6 piercing damage and is grabbed (Escape DC 14; Thieves' Tools DC 13 to disable). CART: two days' rations, a 50-ft coil of rope, and a strongbox (Thieves' Tools DC 15 to pick; 12 gp). SIGNPOST: 'Warden's Walk — North' and 'Greymark — 9 miles'. NORTH TRAIL: exits to The Broken Bridge.",
        "x": 56, "y": 1180, "w": 620
    })

    t = trail(
        "hunters-gate", 1,
        "Follow the old Warden's Walk north and get clear of the castle's hunting ground.",
        "The trees close in behind you. A ruined stone gateway marks the edge of the Mournwatch estate; beyond it an overgrown hunter's path winds north beneath ancient oaks. Dusk is falling, and something moves in the thicket east of the wrecked cart.",
        "2 wolves (Wolf, CR 1/4) shadow the party from the eastern thicket; fire or Intimidation DC 15 drives them off. Hidden snare beside the cart path (DC 15 Perception; 1d6 piercing + grabbed, Escape DC 14 / Thieves' Tools DC 13). Cart holds rations, 50 ft rope, strongbox (Thieves' Tools DC 15, 12 gp). North trail → The Broken Bridge.",
        prev="Castle Mournwatch", nxt=SCENE_NAMES["broken-bridge"],
        prev_label="Castle Mournwatch", next_label="The Broken Bridge"
    )
    extra = {
        "hazards": [
            {"id": "hunters-snare", "name": "Hunter's snare", "spotDC": 15, "disableDC": 13,
             "effect": "1d6 piercing and grabbed; Escape DC 14"}
        ],
        "encounter": {"id": "wolves", "name": "Wolves of the Thicket", "summary": "2 wolves (Wolf, CR 1/4) ambush from the eastern thicket"},
        "loot": ["Torn satchel: 2 potions of healing, 12 sp, silver locket (2 gp)",
                 "Cart: 2 days' rations, 50 ft rope, strongbox (Thieves' Tools DC 15, 12 gp)"]
    }
    return b, b.finish(
        "Part 2, scene 1 of 5. Forest edge with ruined Hunter's Gate, wrecked cart, wolf-den thicket and north trail to The Broken Bridge.",
        t, extra)


# ===========================================================================
# Scene 2 — The Broken Bridge
# ===========================================================================
def build_broken_bridge():
    b = SceneBuilder(202, "broken-bridge", 2400, 1600, nav_order=11)
    b.environment = env(0.48, 0.42, "#b9c8e8")
    b.initial = {"x": 1200, "y": 980, "scale": 0.45}
    W, H = b.width, b.height
    gaps = {"south": [(1120, 1280)], "north": [(1120, 1280)]}
    b.fill_ground()

    # River runs east-west between y=640 and y=960.
    b.add(b.rect(0, 640, W, 320, WATER, stroke="#000000", sw=0))
    b.add(b.rect(0, 730, W, 140, WATER_MID, stroke="#000000", sw=0, alpha=0.55))
    b.add(b.rect(0, 630, W, 18, SAND, stroke="#000000", sw=0))
    b.add(b.rect(0, 952, W, 18, SAND, stroke="#000000", sw=0))
    b.add(b.line(0, 640, W, 640, "#8f8a78", 3, 0.45))
    b.add(b.line(0, 960, W, 960, "#8f8a78", 3, 0.45))
    # wave lines
    waves = []
    for row, (yy, amp) in enumerate(((690, 5), (730, 7), (790, 6), (850, 8), (905, 6), (940, 4))):
        if row == 3 or row == 0:
            continue
        pts = [(x, yy + amp * math.sin(x / 90.0 + row)) for x in range(0, W + 1, 80)]
        for i in range(0, len(pts) - 1, 2):
            if i + 1 < len(pts):
                a, c = pts[i], pts[i + 1]
                if (i // 2 + row) % 5 == 4:
                    continue
                waves.append(b.add(b.line(a[0], a[1], c[0], c[1], WATER_HI, 2, 0.28)))
    for _ in range(26):
        x = b.deco.uniform(20, W - 80)
        y = b.deco.uniform(680, 930)
        b.add(b.ellipse(x, y, b.deco.uniform(22, 60), 4, WATER_HI, stroke="#000000", sw=0, alpha=0.22))

    # Paths (broken at the bridge gap)
    south_path = [(1200, 1600), (1200, 1450), (1200, 1260), (1200, 1090), (1200, 960)]
    north_path = [(1200, 740), (1200, 590), (1200, 420), (1185, 230), (1195, 0)]
    west_south = [(1160, 1265), (940, 1275), (750, 1285), (610, 1260), (545, 1080), (540, 960)]
    west_north = [(540, 640), (548, 520), (720, 470), (960, 500), (1160, 600)]
    east_south = [(1240, 1265), (1480, 1290), (1720, 1270), (1900, 1215), (1960, 1040)]
    east_north = [(1960, 560), (1900, 500), (1700, 460), (1440, 490), (1280, 580), (1220, 650)]
    b.clearing(1200, 1260, 480, 300, alpha=0.85)
    b.clearing(1200, 380, 460, 290, alpha=0.7)
    b.path(south_path, 64, center=DIRT_LT)
    b.path(north_path, 58, center=DIRT_LT)
    b.path(west_south, 34)
    b.path(west_north, 34)
    b.path(east_south, 34)
    b.path(east_north, 34)
    all_paths = [south_path, north_path, west_south, west_north, east_south, east_north]

    # Banks block movement except at the three crossings.
    bank_spans = [(0, 440), (640, 1100), (1300, 1900), (2020, W)]
    for x1, x2 in bank_spans:
        b.wall(x1, 640, x2, 640)
        b.wall(x1, 960, x2, 960)

    # Crossing lines at the river's midline. They do not block movement; the
    # module cancels a move that crosses one and posts the check card.
    for hid, x1, x2, hname, dc, skill, pass_text, fail_text in (
        ("stepping-stones", 440, 640, "Stepping stones", 12, "acr",
         "You cross the stones without slipping.",
         "You slip into the river: 1d6 bludgeoning, prone in the water, DC 14 Athletics to climb out. The GM applies the fall; your move stays blocked."),
        ("broken-span", 1100, 1300, "Broken span", 15, "ath",
         "You clear the 12-ft gap and land on the far side.",
         "You fall 20 ft into the river: 2d6 bludgeoning, prone in the water, swept 20 ft downstream. The GM applies the fall; your move stays blocked."),
        ("fallen-log", 1900, 2020, "Fallen log", 14, "acr",
         "You cross the log.",
         "You slip off the log into the river: 1d6 bludgeoning, prone in the water. The GM applies the fall; your move stays blocked."),
    ):
        w = b.wall(x1, 800, x2, 800, flags={SCOPE: {
            "hazard": hid, "hazardName": hname, "hazardDC": dc, "hazardSkill": skill,
            "hazardPass": pass_text, "hazardFail": fail_text, "part": PART
        }})
        w.update({"light": 0, "sight": 0, "sound": 0, "move": 0})

    # Broken stone bridge (gap y=740..860 between x=1100..1300)
    for (y0, y1) in ((640, 740), (860, 960)):
        b.add(b.rect(1100, y0, 200, y1 - y0, "#5a554d", stroke=INK, sw=3))
        for gy in range(int(y0) + 18, int(y1), 24):
            b.add(b.line(1104, gy, 1296, gy, "#3c3833", 2, 0.55))
        for gx in range(1124, 1300, 34):
            b.add(b.line(gx, y0 + 3, gx, y1 - 3, "#3c3833", 1, 0.35))
        b.add(b.outline(1108, y0 + 5, 184, max(8, y1 - y0 - 10), "#8a8377", 2, 0.6))
    # broken edges
    for ex in range(1100, 1300, 25):
        h = b.deco.uniform(10, 28)
        b.add(b.polygon([(ex, 740), (ex + 24, 740), (ex + 18, 740 - h * 0.3),
                         (ex + 7, 740 + h * 0.2)], "#4e4a43", stroke="#2a2724", sw=1))
        b.add(b.polygon([(ex, 860), (ex + 22, 860), (ex + 9, 860 - h * 0.1),
                         (ex + 15, 860 + h * 0.3)], "#4e4a43", stroke="#2a2724", sw=1))
    for rx, ry, rr in ((1125, 800, 13), (1180, 825, 10), (1260, 795, 12), (1150, 835, 7)):
        b.add(b.ellipse(rx - rr, ry - rr / 2, 2 * rr, rr, "#4a463f", stroke="#221f1c", sw=1, alpha=0.6))
    # side railings (rail walls)
    for rx in (1100, 1300):
        for (y0, y1) in ((640, 740), (860, 960)):
            b.add(b.line(rx, y0, rx, y1, "#3e3a35", 12))
            b.add(b.line(rx - 2, y0 + 3, rx - 2, y1 - 3, "#8a8377", 3, 0.65))
            b.wall(rx, y0, rx, y1)
    b.hidden_note("BROKEN SPAN: 12-ft gap (x=1100..1300, y=740..860).\n"
                  "Leap: DC 15 Athletics with a run (failure: fall 20 ft into river, 2d6 bludgeoning, prone in water, swept 20 ft).\n"
                  "Rope hooked to the north span (DC 14 Athletics to throw, or DC 13 Athletics to climb across).",
                  1030, 748, 340, 70, color="#ff9a9a", flags={"hazard": "broken-span", "part": PART})

    # Stepping stones (west crossing, bank gap x=440..640)
    for sx, sy, rr in ((512, 905, 34), (566, 828, 31), (500, 752, 30), (556, 676, 32)):
        b.add(b.ellipse(sx - rr + 4, sy - rr * 0.7 + 5, 2 * rr, 1.5 * rr, "#000000",
                        stroke="#000000", sw=0, alpha=0.35))
        b.add(b.ellipse(sx - rr, sy - rr * 0.72, 2 * rr, 1.44 * rr, "#77716a", stroke="#23211e", sw=3))
        b.add(b.outline(sx - rr * 0.68, sy - rr * 0.46, rr * 1.36, rr * 0.92, "#a39b8f", 2, 0.55, ell=True))
        b.add(b.ellipse(sx - rr * 0.3, sy - rr * 0.2, rr * 0.5, rr * 0.24, "#4d6a34", stroke="#000000", sw=0, alpha=0.55))
    b.caption("Stepping stones", 430, 1010, 150)
    b.hidden_note("STEPPING STONES: 4 slick stones, each DC 12 Acrobatics.\n"
                  "Failure: slip into river (1d6 bludgeoning, prone in water, DC 14 Athletics to climb out).",
                  420, 588, 310, 48, color="#ff9a9a", flags={"hazard": "stepping-stones", "part": PART})

    # Fallen log (east crossing, bank gap x=1900..2020)
    b.add(b.rect(1934, 556, 54, 488, "#000000", stroke="#000000", sw=0, alpha=0.3))
    b.add(b.rect(1932, 552, 54, 488, BARK, stroke=BARK_DK, sw=4))
    for i in range(6):
        b.add(b.line(1938 + i * 8, 560, 1936 + i * 8, 1032, shade(BARK, -0.35) if i % 2 else shade(BARK, 0.18), 2, 0.55))
    b.add(b.ellipse(1932, 540, 54, 28, shade(BARK, 0.12), stroke=BARK_DK, sw=3))
    b.add(b.outline(1941, 547, 36, 14, "#8a6a4a", 2, 0.6, ell=True))
    b.add(b.ellipse(1932, 1026, 54, 28, shade(BARK, 0.12), stroke=BARK_DK, sw=3))
    b.add(b.outline(1941, 1033, 36, 14, "#8a6a4a", 2, 0.6, ell=True))
    for mx, my, mr in ((1958, 700, 16), (1948, 860, 14), (1962, 960, 12)):
        b.add(b.ellipse(mx - mr, my - mr * 0.5, mr * 2, mr, "#4d6a34", stroke="#26361b", sw=1, alpha=0.75))
    b.caption("Fallen log", 1885, 1066, 120)
    b.hidden_note("FALLEN LOG: DC 14 Acrobatics or DC 12 Athletics to cross.\n"
                  "Mossback can shake the log if he is on it; a fall goes into the river.",
                  1890, 1110, 310, 40, color="#ff9a9a", flags={"hazard": "fallen-log", "part": PART})
    b.hidden_note("RIVER: 15 ft wide, fast current. A creature in the river is swept 20 ft downstream at the start of its turn unless it succeeds at DC 15 Athletics to swim to the nearest bank; an ally can pull it out with DC 14 Athletics.",
                  760, 1090, 380, 58, color="#9ad7ff", flags={"hazard": "river", "part": PART})

    # Carved clue tablet at the south bridgehead
    b.add(b.tablet("Carved on the bridge post:\n\"Quick-foot leads, round-eye follows,\ncrown-antler closes.\"",
                   1330, 978, 300, 78, fs=14))
    b.caption("Carved rhyme", 1385, 1062, 190, tc="#ffe6a3")
    b.signpost(1310, 1350, ["Mossback's Bridge", "Toll: 3 shinies or a hot meal"], w=226)

    # Mossback's den (southeast bank)
    for rx, ry, rr, tone in ((1640, 1150, 52, 1), (1735, 1100, 44, 0), (1820, 1180, 48, 2),
                             (1700, 1260, 40, 1), (1860, 1300, 36, 0), (1560, 1235, 38, 2)):
        b.rock(rx, ry, rr, tone, collide=rr >= 44)
    b.add(b.ellipse(1668, 1210, 150, 80, "#0b0e0c", stroke="#24211c", sw=3))
    b.add(b.outline(1676, 1218, 134, 64, "#3c3833", 2, 0.6, ell=True))
    b.bone_pile(1610, 1330, 22)
    b.bone_pile(1790, 1260, 18)
    b.crate(1815, 1335, 46, 40)
    b.sack(1760, 1350, 16)
    b.add(b.tablet("Mossback's cache", 1795, 1382, 130, 26, fs=12, fill="#17140f", tc="#ffd27f", stroke=GOLD))
    b.hidden_note("MOSSBACK THE BRIDGE-TROLL:\n"
                  "Use the Ogre stat block (CR 2) with Regeneration 5 suppressed for 1 round by fire or acid damage; see docs/encounters.md.\n"
                  "Toll: 3 shiny things (10 gp value), a hot meal/2 days' rations, or a good riddle. DC 18 Persuasion or DC 17 Deception satisfies him; he then grants safe passage.\n"
                  "If attacked or cheated, he fights from the bridge and river; at half HP or on fire he dives into the river and flees. Cache under the south span: 18 gp, 2 potions of healing, silvered shortsword (25 gp), DC 16 Perception to spot from the bank.",
                  1490, 1370, 480, 100, color="#ffbe8a",
                  flags={"encounter": "mossback", "part": PART})
    b.add_light(1710, 1200, 24, 6, "#7ad49a", anim="pulse", alpha=0.3, speed=2, intensity=2)
    b.add_light(550, 800, 18, 4, "#8fd8ef", anim="pulse", alpha=0.22, speed=3, intensity=1.5)
    b.add_light(1960, 800, 16, 4, "#8fd8ef", anim="pulse", alpha=0.2, speed=3, intensity=1.5)
    b.add_light(1120, 648, 14, 4, "#ffb86b", anim="torch", alpha=0.35, speed=3, intensity=2)
    b.add_light(1280, 952, 14, 4, "#ffb86b", anim="torch", alpha=0.35, speed=3, intensity=2)

    # Scatter ground + trees
    avoid_rects = [(1520, 1040, 400, 360), (300, 1000, 380, 300), (1860, 980, 200, 380), (1050, 920, 300, 180)]
    b.scatter_tufts((70, 985, 2330, 1560), 80, paths=all_paths, path_clear=44,
                    avoid=[(1520, 1040, 400, 360)])
    b.scatter_tufts((70, 50, 2330, 620), 80, paths=all_paths, path_clear=44)
    b.border_woods(gaps, kinds=("oak", "oak", "pine", "birch"))

    b.scatter_trees((50, 990, 2350, 1560), 22, paths=all_paths, path_clear=92,
                    clearings=[(1200, 1260, 420, 260)],
                    avoid=avoid_rects, rmin=26, rmax=44, collide_prob=0.28,
                    kinds=("oak", "oak", "pine", "birch"))
    b.scatter_trees((50, 50, 2350, 610), 28, paths=all_paths, path_clear=92,
                    clearings=[(1200, 380, 390, 240)],
                    rmin=26, rmax=44, collide_prob=0.28,
                    kinds=("oak", "oak", "pine", "birch"))
    # bank-side bushes west/east
    for bx, by, br, tone in ((300, 1005, 18, 1), (760, 990, 16, 2), (2120, 990, 20, 0),
                             (760, 610, 17, 1), (2180, 612, 18, 2), (250, 610, 16, 0)):
        b.bush(bx, by, br, tone)

    b.boundary_walls(gaps)

    b.gm_note({
        "key": "broken-bridge", "title": "The Broken Bridge — Overview",
        "read": "The trees open onto a narrow gorge where a chill river churns east to west. A moss-eaten stone bridge once carried the Warden's Walk across, but its middle has fallen into the water. Three ways cross: stepping stones to the west, the broken bridge in the center, and a fallen oak to the east. Beneath the southern span, something big shifts in the shadows.",
        "gm": "GOAL: Cross the river and continue north along the Warden's Walk. THREE CROSSINGS: stepping stones (west, x=440..640 bank gap), broken bridge (center, x=1100..1300), fallen log (east, x=1900..2020). The river is 15 ft wide with a fast current; a creature in the water is swept 20 ft downstream at the start of its turn unless it succeeds at DC 15 Athletics to reach a bank, or an ally pulls it out with DC 14 Athletics. The south approach sign reads 'Mossback's Bridge — Toll: 3 shinies or a hot meal'. The north path exits to The Tangled Hollow; south returns to The Hunter's Gate.",
        "x": 56, "y": 52, "w": 620
    })
    b.gm_note({
        "key": "broken-bridge-hazards", "title": "River & Crossing Hazards",
        "read": "Loose stones and broken masonry litter the water below the gap; the river pulls hard at anything that falls.",
        "gm": "BROKEN SPAN: 12-ft gap. Running leap DC 15 Athletics; failure falls 20 ft into the river (2d6 bludgeoning, prone in water, swept 20 ft downstream). Anchoring a rope to the north span (DC 14 Athletics to throw/hook) grants advantage on jumps or allows a DC 13 Athletics climb across. STEPPING STONES: four slick stones, each DC 12 Acrobatics; failure slips into the river (1d6 bludgeoning, prone in water, DC 14 Athletics to climb out). FALLEN LOG: DC 14 Acrobatics or DC 12 Athletics to cross; Mossback can shake it if he is on it. WATER: see overview for current and swimming.",
        "x": 56, "y": 1170, "w": 620
    })
    b.gm_note({
        "key": "broken-bridge-troll", "title": "Mossback the Bridge-Troll",
        "read": "The rocks by the south-east bank are strewn with bones, a battered crate and a tarred sack. A moss-covered shape shifts under the bridge.",
        "gm": "Mossback (Ogre, CR 2, with Regeneration 5 suppressed for 1 round by fire or acid) lairs beneath the south span. He emerges when anyone sets foot on the bridge or enters the east bank and demands a toll: 'Three shiny things or a hot meal — or a riddle worth my time.' Pay 10 gp in coin/valuables, give 2 days' rations/a hot meal, or succeed at DC 18 Persuasion or DC 17 Deception to satisfy him; he then grants safe passage for the whole party. His riddle: 'What has a crown but no head, watches with round eyes but never sleeps, and runs without feet?' The answer is the three lanterns of the glade. If attacked or cheated, he fights from the bridge and river; at half HP or if set on fire he dives into the river and flees, cursing. CACHE under the south span (DC 16 Perception from the bank): 18 gp, 2 potions of healing, a silvered shortsword worth 25 gp. CLUE: carved at the south bridgehead and on the bridge post: 'Quick-foot leads, round-eye follows, crown-antler closes.' This is the Lantern Glade order: Fox → Owl → Stag.",
        "x": 1510, "y": 1130, "w": 620
    })

    t = trail(
        "broken-bridge", 2,
        "Cross the river and keep north along the Warden's Walk.",
        "The trees open onto a narrow gorge where a chill river churns east to west. A moss-eaten stone bridge once carried the Warden's Walk across, but its middle has fallen into the water. Three ways cross: stepping stones to the west, the broken bridge in the center, and a fallen oak to the east. Beneath the southern span, something big shifts in the shadows.",
        "Three crossings: stepping stones west (4× DC 12 Acrobatics, fall 1d6), broken bridge center (12-ft gap, DC 15 Athletics leap, fall 20 ft / 2d6 + swept), fallen log east (DC 14 Acrobatics / DC 12 Athletics). River current: swept 20 ft unless DC 15 Athletics. Mossback the bridge-troll (Ogre, CR 2, with Regeneration 5 suppressed for 1 round by fire or acid) demands a toll of 10 gp, a hot meal, or a good riddle; DC 18 Persuasion / DC 17 Deception or fight. Cache under south span (DC 16 Perception): 18 gp, 2 potions of healing, silvered shortsword (25 gp). Carved clue: 'Quick-foot leads, round-eye follows, crown-antler closes.' North trail → The Tangled Hollow.",
        prev=SCENE_NAMES["hunters-gate"], nxt=SCENE_NAMES["tangled-hollow"],
        prev_label="The Hunter's Gate", next_label="The Tangled Hollow"
    )
    extra = {
        "hazards": [
            {"id": "broken-span", "name": "Broken bridge span", "leapDC": 15, "fall": "20 ft, 2d6 bludgeoning, swept 20 ft"},
            {"id": "stepping-stones", "name": "Stepping stones", "acrobaticsDC": 12, "fall": "1d6 bludgeoning, prone in water"},
            {"id": "fallen-log", "name": "Fallen log", "acrobaticsDC": 14, "athleticsDC": 12},
            {"id": "river", "name": "River current", "swimDC": 15}
        ],
        "encounter": {"id": "mossback", "name": "Mossback the Bridge-Troll",
                      "summary": "Toll-taker beneath the south span; pay 10 gp/a meal, trick him, or fight (Ogre, CR 2)"},
        "clue": "Quick-foot leads, round-eye follows, crown-antler closes. (Fox → Owl → Stag)",
        "loot": ["Mossback's cache: 18 gp, 2 potions of healing, silvered shortsword (25 gp)"]
    }
    return b, b.finish(
        "Part 2, scene 2 of 5. River gorge with broken stone bridge, stepping stones, fallen log, carved lantern-rhyme clue and Mossback's den.",
        t, extra)


# ===========================================================================
# Scene 3 — The Tangled Hollow
# ===========================================================================
def build_tangled_hollow():
    b = SceneBuilder(203, "tangled-hollow", 2200, 1600, nav_order=12)
    b.environment = env(0.56, 0.3, "#a8e6d2", moon_hue=0.5)
    b.initial = {"x": 1100, "y": 860, "scale": 0.45}
    W, H = b.width, b.height
    gaps = {"south": [(500, 640)], "north": [(1600, 1740)]}
    b.fill_ground()

    main_path = [(560, 1600), (600, 1400), (800, 1220), (1050, 1090), (1160, 900),
                 (1070, 710), (1230, 560), (1480, 470), (1620, 380), (1670, 200), (1670, 0)]
    b.clearing(720, 1330, 300, 240, base="#1c2d1d", mid="#2a4228", alpha=0.9)
    b.clearing(1100, 900, 450, 360, base="#142219", mid="#203525", alpha=0.8)
    b.clearing(1600, 330, 300, 250, base="#1d2e1f", mid="#2c4329", alpha=0.85)
    b.path(main_path, 52, color="#5e4d35", edge="#33281b", center="#77613f")

    # Cliffs (west x<440, east x>1760) with jagged inner edges
    def cliff_poly(west=True):
        pts = []
        steps = 16
        if west:
            pts.append((0, 0))
            for i in range(steps + 1):
                y = H * i / steps
                x = 430 + 26 * math.sin(i * 1.7) + 12 * math.sin(i * 0.6 + 1)
                pts.append((max(392, x), y))
            pts.append((0, H))
        else:
            pts.append((W, 0))
            for i in range(steps + 1):
                y = H * i / steps
                x = W - (430 + 26 * math.sin(i * 1.4 + 2) + 12 * math.sin(i * 0.8))
                pts.append((min(W - 392, x), y))
            pts.append((W, H))
        return pts

    for west in (True, False):
        pts = cliff_poly(west)
        b.add(b.polygon(pts, "#2e332e", stroke="#10130f", sw=4))
        inner = pts[1:-1]
        for off, col, alpha in ((1, "#3c423b", 0.55), (0, "#555c50", 0.35)):
            line_pts = [(x + (off * 8 if west else -off * 8), y) for x, y in inner]
            for (x1, y1), (x2, y2) in zip(line_pts, line_pts[1:]):
                b.add(b.line(x1, y1, x2, y2, col, 8 if off else 3, alpha))
        # moss and cracks
        for _ in range(16):
            if west:
                mx = b.deco.uniform(40, 360)
            else:
                mx = b.deco.uniform(W - 360, W - 40)
            my = b.deco.uniform(90, H - 90)
            rr = b.deco.uniform(24, 60)
            b.add(b.ellipse(mx - rr, my - rr * 0.6, 2 * rr, 1.2 * rr, "#33502e", stroke="#000000", sw=0, alpha=0.4))
        for _ in range(12):
            if west:
                mx = b.deco.uniform(60, 340)
            else:
                mx = b.deco.uniform(W - 340, W - 60)
            my = b.deco.uniform(80, H - 80)
            b.add(b.line(mx, my, mx + b.deco.uniform(-34, 34), my + b.deco.uniform(22, 58), "#1a1d17", 2, 0.55))
        for _ in range(34):
            mx = b.vis.uniform(40, 380) if west else b.vis.uniform(W - 380, W - 40)
            my = b.vis.uniform(40, H - 40)
            rr = b.vis.uniform(16, 36)
            col = b.vis.choice(("#3f453d", "#4a5147", "#353a33"))
            b.add(b.polygon([(mx - rr, my), (mx - rr * 0.3, my - rr * 0.7), (mx + rr * 0.6, my - rr * 0.5),
                             (mx + rr, my + rr * 0.2), (mx + rr * 0.2, my + rr * 0.6),
                             (mx - rr * 0.7, my + rr * 0.4)], col, alpha=0.8, stroke="#10130f", sw=2))
    b.wall(440, 0, 440, H, flags={SCOPE: {"cliff": "west", "part": PART}})
    b.wall(1760, 0, 1760, H, flags={SCOPE: {"cliff": "east", "part": PART}})

    # Cliff-top pines (decorative; unreachable)
    for px, py, pr in ((110, 220, 36), (250, 520, 42), (90, 1080, 40), (300, 1400, 34),
                       (2080, 250, 38), (1930, 640, 44), (2110, 1020, 40), (1960, 1390, 36)):
        b.tree(px, py, pr, collide=False, kind="pine", tone=1, simple=True)

    # Border woods and interior dead/oak trees (keep paths clear)
    b.border_woods(gaps, kinds=("oak", "dead", "pine", "oak"), skip=74)
    b.scatter_trees((480, 40, 1720, 1560), 26, paths=[main_path], path_clear=94,
                    clearings=[(720, 1330, 230, 190), (1600, 330, 240, 200)],
                    avoid=[(640, 1030, 240, 260), (1340, 610, 280, 260), (830, 760, 220, 200)],
                    rmin=24, rmax=42, collide_prob=0.3,
                    kinds=("dead", "dead", "oak", "oak", "pine"), tones=(1, 2, 3))

    # Canopy webs, spider icons and ground webs
    for cx, cy, r in ((860, 1010, 74), (1320, 930, 88), (1140, 600, 72), (1450, 820, 78),
                      (730, 1300, 58), (1520, 320, 62), (960, 760, 60)):
        b.web_cluster(cx, cy, r, strands=10, alpha=0.42)
    b.web_band(920, 1015, 1350, 970, sag=30, rungs=6, alpha=0.6)
    b.web_band(840, 700, 1320, 650, sag=26, rungs=5, alpha=0.55)
    b.web_band(1300, 470, 1660, 400, sag=22, rungs=5, alpha=0.5)
    for sx, sy, ss in ((880, 1010, 0.95), (1330, 930, 1.05), (1150, 600, 0.9),
                       (1450, 820, 0.85), (1530, 320, 0.8)):
        b.spider_icon(sx, sy, ss)

    # Brina's cocoon (west side, early) + dead scout cocoon (east) + empty ones
    b.cocoon(700, 1070, 46, 78, alive=True)
    b.caption("A cocoon twitches", 636, 1208, 140, tc="#ffe6a3")
    b.hidden_note("BRINA OF GREYMARK (alive, cocooned): freeing her takes 1 minute or DC 13 Athletics/Thieves' Tools. She warns of the glade and the Warden, and gives the party a carved fox token (advantage on one check in the Lantern Glade if used).",
                  560, 1270, 330, 78, color="#ffe6a3",
                  flags={"npc": "brina", "part": PART})
    b.cocoon(1420, 660, 44, 74, alive=False)
    b.caption("Cocoon", 1378, 742, 90)
    b.cocoon(940, 820, 40, 68, alive=False)
    b.caption("Cocoon", 900, 894, 90)
    b.sack(1468, 690, 12, "#6d5a3a")
    b.hidden_note("DEAD SCOUT'S COCOON + SATCHEL: 22 gp, potion of healing, masterwork shortsword (worth 25 gp).",
                  1360, 770, 320, 40, color="#ffd27f", flags={"loot": True, "part": PART})
    b.add_light(1160, 900, 30, 7, "#7fe0c0", anim="pulse", alpha=0.3, speed=3, intensity=2)
    b.add_light(1480, 470, 22, 5, "#a6e28f", anim="pulse", alpha=0.25, speed=2, intensity=1.5)
    for mx, my in ((470, 1260), (520, 300), (560, 720), (1700, 1040), (1720, 620), (480, 1480)):
        b.mushroom(mx, my, "#7fe0c0", glow="#7fe0c0")
    for mx, my in ((610, 520), (1650, 880), (1540, 1180)):
        b.mushroom(mx, my, "#c4584d")
    b.scatter_tufts((470, 60, 1730, 1540), 90, paths=[main_path], path_clear=40,
                    avoid=[(620, 1000, 260, 280), (1340, 580, 300, 280), (860, 740, 220, 220)])

    # Hidden hazard notes
    b.hidden_note("WEBBING (bands at y≈1000 and y≈680): DC 17 Perception to notice tripwebs.\n"
                  "Squeeze through DC 15 Acrobatics or rip through DC 16 Athletics; failure = restrained/immobilized (Escape DC 15 or Athletics DC 16).\n"
                  "Fire destroys a 5-ft section in 1 round. Spiders have tremorsense 30 ft and know when a web is disturbed.",
                  760, 1058, 440, 74, color="#ff9a9a", flags={"hazard": "webbing", "part": PART})
    b.hidden_note("SPIDERS OF THE HOLLOW: 2 giant spiders (Giant Spider, CR 1; add a third for 5 PCs).\n"
                  "They cling to the canopy above the central web (DC 18 Perception to spot; Stealth for initiative) and drop on isolated or restrained PCs. If one dies or the web-shrine is burned, the other flees.",
                  1180, 500, 440, 70, color="#ff9a9a", flags={"encounter": "spiders", "part": PART})
    b.hidden_note("EXIT: north-east switchback → The Lantern Glade. South trail → The Broken Bridge.\n"
                  "Optional loose ledge: DC 14 Acrobatics; failure slides 15 ft, 2d6 bludgeoning.",
                  1460, 270, 420, 52, color="#d9c7ff", flags={"exits": True, "part": PART})
    b.add(b.label("↑ The Lantern Glade", 1580, 38, 200, 22, fs=13, tc="#e8dcc0"))
    b.add(b.label("↓ The Broken Bridge", 510, 1552, 190, 22, fs=13, tc="#e8dcc0"))
    b.add(b.plaque("The Tangled Hollow", 780, 60, 300, 38))

    b.boundary_walls(gaps)

    b.gm_note({
        "key": "tangled-hollow", "title": "The Tangled Hollow — Overview",
        "read": "The path drops into a close, humid hollow where grey webs hang between dead trees like funeral shrouds. High rocky cliffs wall the ravine on both sides. Shapes wrapped in silk hang among the branches — and one of them is moving.",
        "gm": "GOAL: Push through the hollow and climb out at the far north-east trail. LAYOUT: the ravine floor runs between cliff walls at x=440 (west) and x=1760 (east); the trail enters south at x≈560 and exits north-east at x≈1670. Web bands cross the path near y≈1000 and y≈680. The spiders hide in the canopy around the central web clusters (DC 18 Perception to spot; Stealth for initiative). BRINA: the living cocoon at (700,1070) holds Brina of Greymark, a merchant bound for Greymark; cutting her free takes 1 minute or DC 13 Athletics/Thieves' Tools. She gives a carved fox token (advantage on one check in the Lantern Glade if used) and shares the rhyme 'Quick-foot leads, round-eye follows, crown-antler closes.' NORTH-EAST EXIT → The Lantern Glade; SOUTH TRAIL → The Broken Bridge.",
        "x": 480, "y": 130, "w": 620
    })
    b.gm_note({
        "key": "tangled-hollow-webs", "title": "Hazard — Webbing",
        "read": "Thin strands glint across the path; thicker sheets hang between the dead trees like sails.",
        "gm": "Sticky curtains of webbing span the hollow (white strands; difficult terrain). DC 17 Perception notices thin tripwebs before touching them. Squeezing through a curtain takes DC 15 Acrobatics (or DC 16 Athletics to rip a hole); failure means the creature is restrained/immobilized by the web (Escape DC 15, or DC 16 Athletics; fire destroys a 5-ft section in 1 round). The spiders have tremorsense 30 ft and know when a web is disturbed. Optional: loose cliff ledge (DC 14 Acrobatics; failure slides 15 ft, 2d6 bludgeoning).",
        "x": 480, "y": 470, "w": 620
    })
    b.gm_note({
        "key": "tangled-hollow-spiders", "title": "Encounter — Spiders of the Hollow & Loot",
        "read": "Many-legged shadows cling to the canopy above the web-choked clearing; a satchel hangs beside a dry cocoon.",
        "gm": "2 giant spiders (Giant Spider, CR 1; add a third for 5 PCs) cling to the canopy above the central web clusters (DC 18 Perception to spot; Stealth for initiative). They drop onto isolated or restrained PCs and retreat if one dies or the central web cluster is burned. Dead scout's cocoon and satchel at (1420,660)/(1468,690): 22 gp, a potion of healing, and a masterwork shortsword worth 25 gp. Empty cocoons at (940,820) hold only bones. If Brina is rescued, she warns that the Warden's Gate only opens for those who carry the lantern sigil or pass its trial.",
        "x": 1150, "y": 1090, "w": 620
    })

    t = trail(
        "tangled-hollow", 3,
        "Get through the web-choked hollow and climb out at the north-east trail.",
        "The path drops into a close, humid hollow where grey webs hang between dead trees like funeral shrouds. High rocky cliffs wall the ravine on both sides. Shapes wrapped in silk hang among the branches — and one of them is moving.",
        "Web bands cross the path (DC 17 Perception to spot; DC 15 Acrobatics or DC 16 Athletics to pass; failure restrained, Escape DC 15 / Athletics DC 16; fire burns a 5-ft section in 1 round). 2 giant spiders ambush from the canopy (DC 18 Perception; Giant Spider, CR 1). Brina of Greymark is cocooned at (700,1070): free her in 1 minute or DC 13 Athletics/Thieves' Tools; she gives a carved fox token (advantage on one Lantern Glade check) and the rhyme 'Quick-foot leads, round-eye follows, crown-antler closes.' Dead scout's cocoon: 22 gp, potion of healing, masterwork shortsword (25 gp). North-east exit → The Lantern Glade.",
        prev=SCENE_NAMES["broken-bridge"], nxt=SCENE_NAMES["lantern-glade"],
        prev_label="The Broken Bridge", next_label="The Lantern Glade"
    )
    extra = {
        "hazards": [
            {"id": "webbing", "name": "Webbing", "spotDC": 17, "acrobaticsDC": 15, "athleticsDC": 16,
             "escapeDC": 15, "effect": "restrained/immobilized"},
            {"id": "loose-ledge", "name": "Loose ledge (optional)", "acrobaticsDC": 14, "effect": "slide 15 ft, 2d6 bludgeoning"}
        ],
        "encounter": {"id": "spiders", "name": "Spiders of the Hollow",
                      "summary": "2 giant spiders (Giant Spider, CR 1) ambush from the canopy"},
        "npc": {"id": "brina", "name": "Brina of Greymark", "x": 700, "y": 1070,
                "reward": "Carved fox token: advantage on one check in the Lantern Glade if used"},
        "loot": ["Dead scout's cocoon: 22 gp, potion of healing, masterwork shortsword (25 gp)"]
    }
    return b, b.finish(
        "Part 2, scene 3 of 5. Cliff-walled web-choked ravine with spider ambush, cocooned merchant Brina and NE exit to The Lantern Glade.",
        t, extra)


# ===========================================================================
# Scene 4 — The Lantern Glade
# ===========================================================================
PUZZLE_WALL_FLAGS = {
    SCOPE: {
        "locked": True,
        "puzzle": PUZZLE_ID,
        "puzzleDetail": "Light the three lanterns in the order of the old rhyme (Fox, Owl, Stag) to part the thorn gate.",
        "part": PART
    }
}


def build_lantern_glade():
    b = SceneBuilder(204, "lantern-glade", 2200, 1600, nav_order=13)
    b.environment = env(0.52, 0.5, "#cfe4ff", moon_hue=0.6)
    b.initial = {"x": 1100, "y": 900, "scale": 0.46}
    W, H = b.width, b.height
    gaps = {"south": [(1030, 1170)], "north": [(1030, 1170)]}
    b.fill_ground()
    cx, cy = 1100, 880

    # Moonlit glade clearing
    b.add(b.ellipse(cx - 780 - 20, cy - 560 - 20, 2 * 800 + 40, 2 * 580 + 40, "#0f1b13",
                    stroke="#000000", sw=0, alpha=0.6))
    b.add(b.ellipse(cx - 780, cy - 560, 1560, 1120, "#233c2a", stroke="#15261a", sw=4))
    b.add(b.ellipse(cx - 660, cy - 470, 1320, 940, "#31523a", stroke="#000000", sw=0, alpha=0.8))
    b.add(b.ellipse(cx - 500, cy - 355, 1000, 710, "#40654a", stroke="#000000", sw=0, alpha=0.8))
    b.add(b.ellipse(cx - 330, cy - 235, 660, 470, "#4d7655", stroke="#000000", sw=0, alpha=0.6))
    b.add_light(cx, cy, 40, 10, "#9ad7ff", anim="pulse", alpha=0.3, speed=2, intensity=1.6)

    south_path = [(1100, 1600), (1100, 1430), (1100, 1260), (1092, 1120), (1100, 990)]
    north_path = [(1100, 880), (1100, 740), (1100, 560), (1100, 420), (1100, 280), (1100, 140), (1100, 0)]
    b.path(south_path, 54, center="#a58d5c")
    b.path(north_path, 54, center="#a58d5c")
    b.path([(1100, 280), (1100, 0)], 54, center="#a58d5c")

    # Moon dais / pool at the centre
    for r, col, alpha in ((170, "#2a4033", 0.9), (132, "#3f5b4b", 0.9), (96, "#64867a", 0.8), (62, "#9cc7cc", 0.55)):
        b.add(b.ellipse(cx - r, cy - r * 0.85, 2 * r, 1.7 * r, col, stroke="#17251f", sw=3 if r > 100 else 2, alpha=alpha))
    b.add(b.ellipse(cx - 60, cy - 46, 120, 92, "#b7dce6", stroke="#dff4ff", sw=2, alpha=0.35))
    b.add(b.label("☾", cx - 36, cy - 34, 72, 60, fs=40, tc="#eaf6ff"))
    b.add(b.ellipse(cx - 10, cy - 2, 20, 10, "#ffe6a3", stroke="#000000", sw=0, alpha=0.5))
    b.caption("Moon dais", cx - 44, cy + 118, 96)

    # Riddle stone west of the south path
    mon_x, mon_y, mon_w, mon_h = 825, 1055, 150, 160
    b.add(b.ellipse(mon_x - 10, mon_y + 8, mon_w + 30, mon_h + 10, "#000000", stroke="#000000", sw=0, alpha=0.35))
    stone = b.add(b.drawing(shape_rect(mon_w, mon_h), mon_x, mon_y,
                            "Quick-foot leads.\nRound-eye follows.\nCrown-antler closes.",
                            "#55524b", 0.97, "#9a9286", 3, 15, "#ffe6a3"))
    stone["flags"][SCOPE] = {"puzzle": PUZZLE_ID, "clue": True, "part": PART}
    b.add(b.outline(mon_x + 8, mon_y + 8, mon_w - 16, mon_h - 16, "#8a8377", 2, 0.5))
    b.caption("Riddle stone", mon_x + 25, mon_y + mon_h + 8, 100)
    b.hidden_note("LANTERN ORDER: Fox (amber, west) → Owl (silver-blue, north-west) → Stag (green, east).\n"
                  "Run the Lantern Glade macro to play the puzzle; it opens the thorn gate at y=280.",
                  mon_x - 150, mon_y - 66, 430, 52, color="#ff9a9a",
                  flags={"puzzle": PUZZLE_ID, "solution": LANTERN_ORDER, "part": PART})

    # Standing stones ring
    stones = []
    for i, deg in enumerate((-157.5, -112.5, -67.5, -22.5, 22.5, 67.5, 112.5, 157.5)):
        a = math.radians(deg)
        sx = cx + 640 * math.cos(a)
        sy = cy + 440 * math.sin(a)
        stones.append((round(sx), round(sy)))
    glyphs = [("☀", "#ffe6a3"), ("◆", LANTERN_COLORS["fox"]), ("●", LANTERN_COLORS["owl"]),
              ("✦", "#cfe4ff"), ("☾", "#cfe4ff"), ("♛", LANTERN_COLORS["stag"]),
              ("✦", "#ffe6a3"), ("☀", "#ffe6a3")]
    for (sx, sy), (gl, col) in zip(stones, glyphs):
        b.standing_stone(sx, sy, rx=28, ry=36, glyph=gl, color=col, collide=True)
    b.hidden_note("Standing stones ring the glade (8 menhirs). Fox, Owl and Stag glyphs echo the lanterns; the old rhyme gives the order.",
                  420, 1300, 400, 40, color="#cfe4ff", flags={"feature": "standing-stones", "part": PART})

    # Lanterns (west, north-west, east)
    b.lantern_post(800, 965, "fox", 1)
    b.lantern_post(985, 640, "owl", 2)
    b.lantern_post(1380, 965, "stag", 3)

    # Thorn gate wall across y=280
    for x1, x2 in ((0, 1030), (1170, 2200)):
        b.wall(x1, 280, x2, 280, flags={SCOPE: {"thornWall": True, "part": PART}})
    # visual brambles
    for x1, x2 in ((0, 1030), (1170, 2200)):
        b.add(b.line(x1, 280, x2, 280, "#182312", 30))
        b.add(b.line(x1, 280, x2, 280, "#33491f", 18))
        xx = x1 + 14
        while xx < x2 - 8:
            yy = 280 + math.sin(xx / 37.0) * 8
            b.add(b.line(xx - 12, yy, xx + 14, yy + b.deco.uniform(-16, 16), "#567431", 4, 0.85))
            b.add(b.line(xx, yy - 13, xx + 10, yy + 13, "#7a9a3f", 2, 0.65))
            if b.deco.random() < 0.45:
                b.add(b.polygon([(xx - 5, yy - 12), (xx + 3, yy - 22), (xx + 5, yy - 10)],
                                "#8fae55", stroke="#22310f", sw=1))
            xx += 26
    # gate door visual
    b.add(b.rect(1034, 266, 132, 28, "#2f2418", stroke="#120d08", sw=2))
    for gx in (1064, 1100, 1136):
        b.add(b.line(gx, 268, gx, 292, "#1c140c", 4, 0.85))
    for gx in (1050, 1114):
        b.add(b.line(gx, 266, gx, 294, "#7d7465", 5, 0.55))
    for vx in range(1040, 1166, 18):
        b.add(b.line(vx, 294, vx + 10, 266, "#567431", 3, 0.8))
    outline = b.add(b.outline(1024, 258, 152, 44, "#7fd4ff", 3, hidden=True))
    outline["flags"][SCOPE] = {"puzzle": PUZZLE_ID, "part": PART}
    b.add(b.label("Thorn gate", 1046, 236, 120, 20, fs=12, tc="#d9f0c0"))
    b.hidden_note("THORN GATE: locked door wall with flag puzzle=\"lantern-glade\".\n"
                  "Lantern Glade macro opens it on a correct sequence (Fox → Owl → Stag). GM reset relocks it.\n"
                  "Forcing: brambles AC 15, 40 HP per 5-ft section, vulnerability to fire; DC 20 Athletics to tear through or DC 18 Thieves' Tools to unpick (1 minute per attempt, attracts the glade's keeper).",
                  880, 312, 510, 70, color="#9ad7ff",
                  flags={"puzzle": PUZZLE_ID, "gate": True, "part": PART})
    b.add(b.label("↑ The Warden's Gate", 1020, 38, 200, 22, fs=13, tc="#e8dcc0"))
    b.add(b.label("↓ The Tangled Hollow", 1000, 1552, 210, 22, fs=13, tc="#e8dcc0"))
    b.add(b.plaque("The Lantern Glade", 900, 64, 300, 38))

    # Keeper's great oak east + scatter outside clearing
    b.tree(1940, 620, 62, collide=True, kind="oak", tone=2)
    b.caption("The Keeper's oak", 1878, 700, 150)
    b.hidden_note("KEEPER ELOWEN watches unseen from the great oak (DC 22 Perception or DC 20 Nature to sense her).\n"
                  "She does not attack a respectful party. On solving the riddle she appears, praises them, heals each PC 1d8 HP and grants a +1 status bonus to saves vs. fear for 24 hours. If the party attacks the grove or burns the brambles, she defends it (dryad/plant guardian scaled to the party), preferring to drive them off.",
                  1700, 470, 460, 76, color="#ffe6a3",
                  flags={"npc": "elowen", "part": PART})

    b.border_woods(gaps, kinds=("birch", "oak", "oak", "birch"), skip=76)
    b.scatter_trees((60, 60, 2140, 1540), 36, paths=[south_path, north_path], path_clear=96,
                    clearings=[(cx, cy, 780, 560)], avoid=[(1860, 560, 170, 180)],
                    rmin=24, rmax=42, collide_prob=0.2,
                    kinds=("oak", "birch", "birch", "pine"), tones=(1, 2, 3))
    # fireflies
    for fx, fy, col in ((700, 640, "#e8ffb0"), (1500, 690, "#e8ffb0"), (1330, 1120, "#cfe4ff"), (900, 1360, "#e8ffb0")):
        b.add_light(fx, fy, 8, 2, col, anim="pulse", alpha=0.28, speed=3, intensity=1.5)
    # ground tufts only outside the dais
    b.scatter_tufts((120, 90, 2080, 1520), 90, paths=[south_path, north_path], path_clear=40,
                    avoid=[(820, 700, 560, 420), (780, 1020, 260, 240)])

    b.boundary_walls(gaps)
    # interior puzzle door (added after boundary for clarity; id independent)
    b.wall(1030, 280, 1170, 280, door=1, ds=2, flags=PUZZLE_WALL_FLAGS)

    b.gm_note({
        "key": "lantern-glade", "title": "The Lantern Glade — Overview & Puzzle",
        "read": "The ravine opens into a round glade washed in silver moonlight. Eight ancient stones ring a mossy clearing, and three unlit lanterns stand on posts — one carved with a fox, one with an owl, one with a stag. At the glade's north edge, a wall of thorned brambles bars the way. A moss-covered monolith at the south entrance bears a weathered rhyme.",
        "gm": "GOAL: Solve the riddle of the lanterns to part the thorn gate and earn the Warden's Favor. RIDDLE: 'Quick-foot leads. Round-eye follows. Crown-antler closes.' ORDER: Fox → Owl → Stag. Run the Lantern Glade macro: click the lanterns in order and confirm. The macro opens the locked thorn gate at y=280 (wall flag puzzle=\"lantern-glade\"); GM Reset relocks it. Wrong order: the lanterns gutter out, the brambles tighten, sequence resets. After repeated wrong attempts the glade may lash out (GM option: nearest creature makes DC 16 Dexterity save or takes 2d6 piercing from thorns). SUCCESS: the lanterns blaze in sequence, the gate opens and the party gains the Warden's Favor — the Forest Trail macro shows the sigil lit, and the Hollow Warden at the final gate recognizes it. North gate → The Warden's Gate; south path → The Tangled Hollow.",
        "x": 56, "y": 52, "w": 620
    })
    b.gm_note({
        "key": "lantern-glade-keeper", "title": "Keeper Elowen & Forcing the Gate",
        "read": "The great oak at the glade's edge rustles though there is no wind; a pair of bright eyes regards you from its boughs.",
        "gm": "KEEPER ELOWEN watches unseen from her great oak at (1940,620) (DC 22 Perception or DC 20 Nature to sense her). She does not attack a party that treats the glade with respect. When the riddle is solved she appears, praises them, and offers a boon: each PC regains 1d8 HP and gains a advantage on saves against fear for 24 hours. If the party attacks the trees or tries to burn the brambles, she defends the glade (use the Elowen stat block in docs/encounters.md); she prefers to frighten and drive off rather than kill. FORCING THE THORN GATE: brambles AC 15, 40 HP per 5-ft section, vulnerability to fire; DC 20 Athletics to tear through a section or DC 18 Thieves' Tools to unpick the vines (1 minute per attempt, attracts the keeper). Opening the gate by force earns no Warden's Favor.",
        "x": 56, "y": 1120, "w": 620
    })
    b.gm_note({
        "key": "lantern-glade-exits", "title": "Clues, Boons & Links",
        "read": "The rhyme is carved deep into the riddle stone: Quick-foot leads. Round-eye follows. Crown-antler closes.",
        "gm": "CLUE: Fox lantern at west (800,965) = quick-foot; Owl lantern at north-west (985,640) = round-eye; Stag lantern at east (1380,965) = crown-antler. The Mossback clue and Brina's rhyme in earlier scenes say the same. STANDING STONES: eight menhirs surround the moon dais; the carved Fox, Owl and Stag stones echo the lantern order. BRINA'S FOX TOKEN (if rescued in the Tangled Hollow): grants a advantage on one check made to solve or force the glade. NORTH: opened thorn gate leads to The Warden's Gate. SOUTH: returns to The Tangled Hollow.",
        "x": 1490, "y": 1120, "w": 620
    })

    t = trail(
        "lantern-glade", 4,
        "Solve the riddle of the lanterns to part the thorn gate and earn the Warden's Favor.",
        "The ravine opens into a round glade washed in silver moonlight. Eight ancient stones ring a mossy clearing, and three unlit lanterns stand on posts — one carved with a fox, one with an owl, one with a stag. At the glade's north edge, a wall of thorned brambles bars the way. A moss-covered monolith at the south entrance bears a weathered rhyme.",
        "Puzzle: light Fox → Owl → Stag (riddle: 'Quick-foot leads. Round-eye follows. Crown-antler closes.'). Run the Lantern Glade macro to play it; it opens the locked thorn gate at y=280. Wrong order resets the lanterns; after repeated failures the glade may lash out (DC 16 Dexterity save or 2d6 piercing). Success earns the Warden's Favor (recognized at the Warden's Gate). Keeper Elowen watches from the great oak at (1940,620): on success she offers a boon (1d8 HP and +1 status vs. fear for 24 hours); if attacked or the brambles are burned she defends the glade. Forcing the gate: AC 15, 40 HP per 5-ft section, vulnerability to fire, DC 20 Athletics or DC 18 Thieves' Tools (1 minute). North gate → The Warden's Gate.",
        prev=SCENE_NAMES["tangled-hollow"], nxt=SCENE_NAMES["wardens-gate"],
        prev_label="The Tangled Hollow", next_label="The Warden's Gate"
    )
    extra = {
        "puzzle": {
            "id": PUZZLE_ID,
            "name": "The Lantern Glade",
            "room": "Lantern Glade",
            "clue": "Quick-foot leads. Round-eye follows. Crown-antler closes.",
            "flavor": "Three unlit lanterns stand in the moonlit glade: a fox in the west, an owl to the north-west and a stag in the east. Light them in the order the old rhyme demands.",
            "solutionHash": LANTERN_HASH,
            "lanterns": [
                {"id": "fox", "name": "Fox", "glyph": LANTERN_GLYPHS["fox"], "x": 800, "y": 965, "order": 1},
                {"id": "owl", "name": "Owl", "glyph": LANTERN_GLYPHS["owl"], "x": 985, "y": 640, "order": 2},
                {"id": "stag", "name": "Stag", "glyph": LANTERN_GLYPHS["stag"], "x": 1380, "y": 965, "order": 3}
            ],
            "order": LANTERN_ORDER,
            "unlocks": "Thorn gate (1030,280)-(1170,280)",
            "failure": "The lanterns gutter out; sequence resets. Repeated failures stir the glade.",
            "success": "Thorn gate opens; the party gains the Warden's Favor."
        },
        "clue": "Quick-foot leads. Round-eye follows. Crown-antler closes. (Fox → Owl → Stag at the lantern posts: west, north-west, east)",
        "npc": {"id": "elowen", "name": "Elowen, Keeper of the Glade", "x": 1940, "y": 620}
    }
    return b, b.finish(
        "Part 2, scene 4 of 5. Moonlit ring of standing stones with three lantern posts (Fox, Owl, Stag), riddle monolith, keeper's oak and locked thorn gate for the Lantern Glade puzzle.",
        t, extra)


# ===========================================================================
# Scene 5 — The Warden's Gate
# ===========================================================================
WARDEN_WALL_FLAGS = {
    SCOPE: {
        "locked": True,
        "wardenGate": True,
        "name": "The Warden's Gate",
        "detail": "Unlock or open once the Hollow Warden is appeased, the trial is passed, or the corruption is defeated. GM: use the Forest Trail macro button or unlock the door manually.",
        "part": PART
    }
}


def build_wardens_gate():
    b = SceneBuilder(205, "wardens-gate", 2200, 1600, nav_order=14)
    b.environment = env(0.46, 0.4, "#f6d6c0", moon_hue=0.8)
    b.initial = {"x": 1080, "y": 900, "scale": 0.46}
    W, H = b.width, b.height
    gaps = {"south": [(1020, 1180)], "north": [(1020, 1180)]}
    b.fill_ground()

    cx, cy = 1100, 960
    b.add(b.ellipse(cx - 820 - 20, cy - 600 - 20, 2 * 840 + 40, 2 * 620 + 40, "#0f1a12",
                    stroke="#000000", sw=0, alpha=0.58))
    b.add(b.ellipse(cx - 820, cy - 600, 1640, 1200, "#213a28", stroke="#132417", sw=4))
    b.add(b.ellipse(cx - 680, cy - 490, 1360, 980, "#2e4f36", stroke="#000000", sw=0, alpha=0.8))
    b.add(b.ellipse(cx - 480, cy - 340, 960, 680, "#3d6246", stroke="#000000", sw=0, alpha=0.75))

    south_path = [(1100, 1600), (1100, 1400), (1020, 1210), (900, 1060), (852, 900),
                  (872, 760), (960, 600), (1060, 440), (1100, 300)]
    north_path = [(1100, 300), (1100, 160), (1100, 0)]
    b.path(south_path, 56, center="#a58d5c")
    b.path(north_path, 56, color="#8d7d61", edge="#4d4433", center="#b5a37f")
    b.path([(1080, 300), (1120, 300)], 84, color="#8d7d61", edge="#4d4434")

    # Standing stones (4) around the clearing
    for sx, sy, glyph, col, name in (
            (537, 740, "◆", LANTERN_COLORS["fox"], "fox"),
            (1663, 740, "●", LANTERN_COLORS["owl"], "owl"),
            (537, 1180, "♛", LANTERN_COLORS["stag"], "stag"),
            (1663, 1180, "✦", GOLD, "warden")):
        b.standing_stone(sx, sy, rx=34, ry=46, glyph=glyph, color=col, collide=True,
                         flags={"glyph": name, "part": PART})

    # The Warden's Seat — ancient tree with antlered crown and hollow eyes
    seat_x, seat_y = 1100, 650
    b.add(b.ellipse(seat_x - 165, seat_y - 130, 330, 270, "#16261a", stroke="#0d1710", sw=3, alpha=0.7))
    b.add(b.ellipse(seat_x - 120, seat_y - 95, 240, 200, "#2c4b30", stroke="#000000", sw=0, alpha=0.7))
    # roots
    for a_deg, length in ((200, 150), (160, 130), (20, 140), (340, 155), (250, 115), (290, 125)):
        a = math.radians(a_deg)
        x1, y1 = seat_x + math.cos(a) * 55, seat_y + math.sin(a) * 45
        x2, y2 = seat_x + math.cos(a) * length, seat_y + math.sin(a) * length * 0.8
        mx, my = (x1 + x2) / 2 + math.sin(a) * 18, (y1 + y2) / 2 - math.cos(a) * 14
        b.add(b.line(x1, y1, mx, my, BARK_DK, 14))
        b.add(b.line(mx, my, x2, y2, BARK_DK, 9))
        b.add(b.line(x1, y1 - 2, mx, my - 2, BARK_LT, 3, 0.5))
    # trunk canopy silhouette (top-down): dark ring + bark trunk
    b.add(b.ellipse(seat_x - 132, seat_y - 112, 264, 224, "#11301c", stroke="#08150e", sw=3))
    for bx, by, br in ((seat_x - 100, seat_y - 40, 62), (seat_x + 30, seat_y - 80, 58),
                       (seat_x - 20, seat_y + 15, 66), (seat_x + 55, seat_y + 5, 50)):
        b.add(b.ellipse(bx, by, 2 * br, 2 * br * 0.85, "#24502c", stroke="#122b1b", sw=2))
    b.add(b.ellipse(seat_x - 82, seat_y - 74, 164, 148, BARK, stroke=BARK_DK, sw=4))
    b.add(b.outline(seat_x - 68, seat_y - 60, 136, 120, BARK_LT, 3, 0.55, ell=True))
    for gy in range(int(seat_y - 56), int(seat_y + 60), 18):
        b.add(b.line(seat_x - 66, gy, seat_x + 66, gy + 5, shade(BARK, -0.35), 2, 0.45))
    # hollow + emerald eyes
    b.add(b.ellipse(seat_x - 44, seat_y - 42, 88, 104, "#0c1410", stroke="#050907", sw=4))
    b.add(b.outline(seat_x - 34, seat_y - 32, 68, 84, "#2a3a2c", 2, 0.7, ell=True))
    for ex in (seat_x - 23, seat_x + 9):
        b.add(b.ellipse(ex, seat_y - 20, 14, 8, "#8dffb8", stroke="#0f3a22", sw=1, alpha=0.95))
    b.add_light(seat_x, seat_y - 8, 30, 9, "#7dffb0", anim="pulse", alpha=0.42, speed=2, intensity=2)
    b.add_light(seat_x, seat_y - 20, 12, 4, "#b8ffd6", anim="pulse", alpha=0.3, speed=2, intensity=1.5)
    # antlers rising from the crown
    for side in (-1, 1):
        base_x, base_y = seat_x + side * 42, seat_y - 82
        b.add(b.line(base_x, base_y, base_x + side * 46, base_y - 70, "#b9ad98", 9))
        b.add(b.line(base_x + side * 46, base_y - 70, base_x + side * 104, base_y - 120, "#d6ccb6", 7))
        b.add(b.line(base_x + side * 46, base_y - 70, base_x + side * 70, base_y - 130, "#d6ccb6", 6))
        b.add(b.line(base_x + side * 74, base_y - 96, base_x + side * 118, base_y - 78, "#c9bfa8", 5))
        b.add(b.line(base_x + side * 54, base_y - 104, base_x + side * 34, base_y - 148, "#c9bfa8", 5))
        b.add(b.line(base_x + side * 84, base_y - 108, base_x + side * 70, base_y - 152, "#c9bfa8", 4))
    b.caption("The Warden's Seat", seat_x - 86, seat_y + 100, 172)
    seat_flags = {SCOPE: {"wardenSeat": True, "part": PART}}
    b.wall(seat_x - 92, seat_y - 92, seat_x + 92, seat_y - 92, flags=seat_flags)
    b.wall(seat_x + 92, seat_y - 92, seat_x + 92, seat_y + 92, flags=seat_flags)
    b.wall(seat_x + 92, seat_y + 92, seat_x - 92, seat_y + 92, flags=seat_flags)
    b.wall(seat_x - 92, seat_y + 92, seat_x - 92, seat_y - 92, flags=seat_flags)
    b.hidden_note("THE HOLLOW WARDEN: ancient tree guardian bound by a thorn-bramble crown.\n"
                  "If the party has the Warden's Favor (Lantern Glade solved), it recognizes the fox-owl-stag sigil, is cleansed and opens the gate.\n"
                  "Otherwise choose: Trial of the Wood (3 successes before 3 failures), combat (plant/wood guardian scaled to party; fire weakness; yields at 25% HP), or clever play (+1 automatic success).",
                  seat_x - 260, seat_y - 260, 520, 78, color="#b8ffd6",
                  flags={"encounter": "hollow-warden", "part": PART})

    # Ancient wall + Warden's Gate across y=300 (visual spans; wall docs added at the end)
    b.stone_wall(0, 300, 956, 300, thick=30)
    b.stone_wall(1244, 300, 2200, 300, thick=30)
    # gate towers
    for tx in (960, 1180):
        b.add(b.rect(tx - 6, 254, 74, 92, "#000000", stroke="#000000", sw=0, alpha=0.3))
        b.add(b.rect(tx, 250, 68, 96, STONE, stroke=INK, sw=3))
        b.add(b.outline(tx + 7, 257, 54, 82, STONE_HI, 2, 0.65))
        for by in (270, 298, 326):
            b.add(b.line(tx + 4, by, tx + 64, by, STONE_DK, 2, 0.55))
        b.add(b.ellipse(tx + 8, 262, 34, 18, "#4d6a34", stroke="#26361b", sw=1, alpha=0.7))
        b.add(b.rect(tx + 24, 292, 20, 14, "#14120e", stroke=GOLD, sw=1, alpha=0.75))
    # door leaves visual
    b.add(b.rect(1022, 284, 156, 34, "#3a2a1a", stroke="#100b06", sw=3))
    for gx in (1070, 1100, 1130):
        b.add(b.line(gx, 286, gx, 316, "#1c130b", 4, 0.85))
    for gx in (1048, 1152):
        b.add(b.line(gx, 284, gx, 318, "#7d7465", 4, 0.7))
    for gx in range(1032, 1176, 16):
        b.add(b.line(gx, 316, gx + 10, 286, "#567431", 2, 0.65))
    b.add(b.ellipse(1092, 294, 16, 16, GOLD, stroke="#5a4208", sw=2, alpha=0.85))
    outline = b.add(b.outline(1014, 276, 172, 50, "#ffd27f", 3, hidden=True))
    outline["flags"][SCOPE] = {"wardenGate": True, "part": PART}
    b.add(b.plaque("The Warden's Gate", 955, 214, 290, 40))
    b.add(b.plaque("Wayfarer's Road — Greymark", 920, 44, 360, 40, fs=20))
    b.add(b.label("↑ Wayfarer's Road — Greymark", 1000, 96, 230, 22, fs=13, tc="#e8dcc0"))
    b.add(b.label("↓ The Lantern Glade", 1010, 1552, 210, 22, fs=13, tc="#e8dcc0"))
    b.hidden_note("WARDEN'S GATE: locked door wall, flag wardenGate=true.\n"
                  "Open it when the Hollow Warden is appeased, the trial is passed, or the corruption is defeated.\n"
                  "GM: use the Forest Trail macro's 'Open the Warden's Gate' button, or unlock/open the door manually.",
                  840, 336, 500, 70, color="#ffd27f",
                  flags={"gate": "wardens-gate", "part": PART})

    # Braziers at the gate + lights
    b.brazier(915, 372)
    b.brazier(1285, 372)
    b.add_light(994, 296, 14, 4, "#ffd27f", anim="torch", alpha=0.35, speed=3, intensity=2)
    b.add_light(1206, 296, 14, 4, "#ffd27f", anim="torch", alpha=0.35, speed=3, intensity=2)
    for gx, gy, col in ((700, 900, "#e8ffb0"), (1540, 980, "#e8ffb0"), (1240, 1280, "#cfe4ff"), (480, 980, "#ffd27f"), (1740, 1000, "#ffd27f")):
        b.add_light(gx, gy, 8, 2, col, anim="pulse", alpha=0.26, speed=3, intensity=1.5)

    # Woods: border, ancient flanking trees, scatter outside the hilltop clearing
    b.border_woods(gaps, kinds=("oak", "oak", "pine", "birch"), skip=76)
    for tx, ty, tr in ((252, 590, 68), (1950, 590, 68), (252, 1330, 64), (1950, 1330, 64)):
        b.tree(tx, ty, tr, collide=True, kind="oak", tone=(tx + ty) % 4)
    b.scatter_trees((60, 360, 2140, 1540), 32, paths=[south_path], path_clear=96,
                    clearings=[(cx, cy, 820, 600)],
                    avoid=[(860, 560, 480, 400)], rmin=26, rmax=46, collide_prob=0.24,
                    kinds=("oak", "oak", "birch", "pine"), tones=(1, 2, 3))
    b.scatter_tufts((120, 360, 2080, 1520), 95, paths=[south_path], path_clear=40,
                    avoid=[(900, 560, 400, 360), (700, 700, 800, 500)])
    b.scatter_tufts((80, 100, 2120, 255), 35, paths=[north_path], path_clear=44)

    b.boundary_walls(gaps)
    for x1, x2 in ((0, 1020), (1180, 2200)):
        b.wall(x1, 300, x2, 300, flags={SCOPE: {"ancientWall": True, "part": PART}})
    b.wall(1020, 300, 1180, 300, door=1, ds=2, flags=WARDEN_WALL_FLAGS)

    b.gm_note({
        "key": "wardens-gate", "title": "The Warden's Gate — Overview",
        "read": "Beyond the brambles, the forest climbs to a hilltop ringed by standing stones. At its heart stands an ancient tree with a hollow like a dark doorway; antlered branches twist above it. At the crest, a massive stone wall and gate bar the road north — the Warden's Gate. On the stones are carved a fox, an owl, and a stag. As you approach, roots grind across the earth and two emerald lights open in the hollow of the tree.",
        "gm": "GOAL: Pass the Warden's Gate and reach the Wayfarer's Road beyond — by earning the Warden's blessing, passing its trial, or defeating the corruption that grips it. THE HOLLOW WARDEN: the ancient tree at (1100,650) is gripped by a thorn-bramble crown and challenges the party: 'Who walks my Walk?' It does not fight to the death. IF THE PARTY HAS THE WARDEN'S FAVOR (Lantern Glade State journal reports solved): the fox-owl-stag sigils on the standing stones answer; the Warden bows, the crown withers, and it opens the gate in peace and grants the Warden's Boon. If the party earned the favor but the puzzle state was reset, ask the players how they lit the lanterns and rule generously. GATE: locked door wall flagged wardenGate=true at (1020,300)-(1180,300); open it manually or with the Forest Trail GM button once the Warden is appeased or defeated. NORTH ROAD: exits to the Wayfarer's Road and Greymark — the end of Part 2. SOUTH PATH: returns to The Lantern Glade.",
        "x": 56, "y": 52, "w": 620
    })
    b.gm_note({
        "key": "wardens-gate-trial", "title": "The Hollow Warden — Trial & Combat",
        "read": "The antlered branches creak as the tree leans forward; roots coil like waiting serpents, and the emerald lights fix on each of you in turn.",
        "gm": "TRIAL OF THE WOOD (skill challenge): the party must earn 3 successes before 3 failures; each PC attempts one check per round. Suggested checks: Athletics DC 15 (wrestle the roots), Acrobatics DC 15 (slip through lashing branches), Survival or Nature DC 15 (read the old paths and calm the grove), Persuasion or Religion DC 16 (invoke the old oaths of the Warden's Walk). Each round any PC fails, roots lash the whole party: 1d6 bludgeoning damage, DC 15 Dexterity save. Three successes: the crown recedes, the Warden opens the gate and grants the Boon. CLEVER PLAY: presenting something from the forest (Brina's fox token, Mossback's peace, or the lantern rhyme) or a successful DC 18 Persuasion/Religion check at the parley earns one automatic success toward the trial. COMBAT: use the Awakened Tree stat block (Awakened Tree, CR 2; see docs/encounters.md). Vulnerable to fire; roots have reach 15 ft; it yields when reduced to 25% HP or after burning for 2 rounds — the bramble crown burns away and it collapses into a peaceful ancient tree. It never fights to the death. If the party has the Warden's Favor, no fight or trial is needed unless they attack it first.",
        "x": 56, "y": 1150, "w": 620
    })
    b.gm_note({
        "key": "wardens-gate-reward", "title": "Rewards, Exits & Part 2 Ending",
        "read": "The Warden's Gate opens onto a pale road between silver birches; the first grey light of dawn shows above the trees.",
        "gm": "WARDEN'S BOON: the Warden opens the gate and gives each PC a charm of silver-green wood (single use: crush it to regain 1d8 HP, or the GM can swap for a level-appropriate consumable/boon). If the Warden was cleansed by the Lantern Glade favor, it also tells the party the road to Greymark is clear and that the castle's hunters will not follow past the gate. If defeated in combat, the surviving wood can be gathered: 50 gp worth of silver-green heartwood. END OF PART 2: the road north leads to the Wayfarer's Road and the village of Greymark. The south path backtracks to The Lantern Glade. The forest trail tracker can be reset or kept completed for the next chapter.",
        "x": 1490, "y": 1150, "w": 620
    })

    t = trail(
        "wardens-gate", 5,
        "Pass the Warden's Gate and reach the Wayfarer's Road — by earning the Warden's blessing, passing its trial, or defeating the corruption that grips it.",
        "Beyond the brambles, the forest climbs to a hilltop ringed by standing stones. At its heart stands an ancient tree with a hollow like a dark doorway; antlered branches twist above it. At the crest, a massive stone wall and gate bar the road north — the Warden's Gate. On the stones are carved a fox, an owl, and a stag. As you approach, roots grind across the earth and two emerald lights open in the hollow of the tree.",
        "The Hollow Warden (ancient tree guardian at 1100,650) is gripped by a bramble crown and asks 'Who walks my Walk?' If the party has the Warden's Favor (Lantern Glade solved), the fox-owl-stag sigil cleanses it: it opens the gate and grants the Boon. Otherwise: Trial of the Wood (party gains 3 successes before 3 failures; Athletics/Acrobatics/Nature/Survival DC 15, Persuasion/Religion DC 16; each failed round roots lash for 1d6 bludgeoning, DC 15 Dexterity save; clever play or DC 18 Persuasion/Religion earns 1 automatic success), or combat vs a scaled plant/wood guardian (Awakened Tree, CR 2; vulnerable to fire; yields at 25% HP). The Warden's Gate is the locked wardenGate door at (1020,300)-(1180,300): unlock/open via the Forest Trail GM button or manually. Reward: Warden's Boon — each PC gains a single-use silver-green wood charm that restores 1d8 HP. North road leads to the Wayfarer's Road and Greymark, ending Part 2.",
        prev=SCENE_NAMES["lantern-glade"], nxt="",
        prev_label="The Lantern Glade", next_label="Wayfarer's Road — Part 2 complete"
    )
    extra = {
        "encounter": {"id": "hollow-warden", "name": "The Hollow Warden",
                      "summary": "Trial (3 successes before 3 failures), combat with a scaled plant/wood guardian, or parley with Warden's Favor"},
        "reward": "Warden's Boon: each PC gains a single-use silver-green wood charm that restores 1d8 HP when crushed",
        "destination": "Wayfarer's Road / Greymark — end of Part 2"
    }
    return b, b.finish(
        "Part 2, scene 5 of 5. Hilltop ring of fox/owl/stag standing stones, the Hollow Warden's antlered seat and the locked Warden's Gate leading to the Wayfarer's Road.",
        t, extra)


BUILDERS = [
    ("hunters-gate", build_hunters_gate),
    ("broken-bridge", build_broken_bridge),
    ("tangled-hollow", build_tangled_hollow),
    ("lantern-glade", build_lantern_glade),
    ("wardens-gate", build_wardens_gate),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for stage_id, builder in BUILDERS:
        b, scene = builder()
        path = OUT / SCENE_FILES[stage_id]
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(scene, f, indent=2, ensure_ascii=False)
            f.write("\n")
        doors = sum(1 for w in scene["walls"] if w["door"] != 0)
        print(f"{path.name}: walls={len(scene['walls'])} doors={doors} "
              f"drawings={len(scene['drawings'])} lights={len(scene['lights'])}")


if __name__ == "__main__":
    main()
