#!/usr/bin/env python3
"""The core roster, tier 2 (docs/BACKLOG.md issue #157, proposal B7 of
docs/VISUAL_PROPOSALS.md): the four tanks and the Ranger, modernised.

  1TNK  1tnk.png   Light Tank     (the Consortium)  hull 32 + turret 32, 24 px
  2TNK  2tnk.png   Medium Tank    (the Consortium)  hull 32 + turret 32, 36 px
  JEEP  jeep.png   Ranger         (the Consortium)  hull 32 + turret 32, 24 px
  3TNK  3tnk.png   Heavy Tank     (the Assembly)    hull 32 + turret 32, 36 px
  4TNK  4tnk.png   Mammoth Tank   (the Assembly)    hull 32 + turret 32, 48 px

and, since issue #158 (tier 3), three more on the same renderer:

  APC   apc.png    APC                     (the Assembly)    hull 32 + rear ramp 6, 24 px
  ARTY  arty.png   Artillery               (the Consortium)  hull 32, 48 px (stock 24; drawn x1.35)
  V2RL  v2rl.png   Surge Rocket Launcher   (the Assembly)    loaded 32 + empty 32 + raised 8 + 8, 48 px
                                                             (stock 40; drawn x1.25)

The owner asked for softer edges on these (see soften()) and for the Artillery
and the launcher to be bigger; their selection bounds and the Artillery's
muzzle offset moved with the bigger frames (rules/vehicles.yaml).

Each sheet mirrors its stock .shp frame for frame (64 frames: the hull's 32
facings, then the turret's, frame 0 north, counter-clockwise) at the stock
frame size, so the sequences change by Filename only, the selection boxes and
health bars stay where they were, and the husks (`*.destroyed`, the same sheet
under a dark overlay) need no art of their own. The build-menu icons stay stock.

The owner's design (2026-12-15): angular, faceted armour on every vehicle; a
remote gun pod on the turret roof, a sensor mast (not on the 24 px Light Tank,
where it would be clutter) and a pale running-light strip across the nose. The
Consortium is sleek - wedge hulls, the solar strip on the rear deck, a closed
armoured scout car for the Ranger; the Assembly is just as modern but heavier -
grey add-on armour bricks, a slat cage across the rear, twin guns, and angular
missile pods on the Mammoth.

The renderer is NOT gen_concept_art's mesh_frame/_mesh_render. A first draft
on that path was rejected (2026-12-14: "the original ones have way better
shading and thus are better visible on all kinds of bgs"): the LANCZOS
downscale blurs face boundaries into a narrow band of mid tones. This one draws
the stock way - art rule 31 in CLAUDE.md:
  * every native pixel belongs to the faces that cover it in a 4x id buffer
    (no colour blending); small parts (order >= 2) count double so a 1 px lamp
    or mast survives;
  * team colour covers hull and turret and spans the whole remap ramp, from 80
    on lit tops to 93 on faces turned from the light (`ramp_index`), with the
    turret two steps darker than the hull so the two separate;
  * a pixel shared by several faces of one material takes their
    coverage-weighted tone - the owner asked for softer, less pixelated edges
    after the first sharp version;
  * a light speckle (one ramp step on about a tenth of the pixels) for worn paint;
  * a dark lower contour (the team colour's own dark end, black only under
    dark parts) and a slightly darker right edge, which is what keeps a
    vehicle readable on snow and on dark ground alike.
The light (`VLIGHT`) comes from above-left, lower than the buildings' key light,
so tops, lit flanks and shaded flanks land on clearly different steps.

The turret frames are drawn at the hull's own origin, because the engine draws
the turret at the actor's centre plus `Turreted.Offset` (zero for the tanks,
128 up for the Ranger's gun mount, subtracted from the mount's height here).
Turret frames carry no shadow stencil; the hull's shadow is the vehicle's.

Usage:
    python3 gen_tanks.py
Writes the sheets next to this file (mods/sungrid/bits/).
"""
import math

from PIL import Image, ImageDraw

import gen_concept_art as G
from gen_concept_art import (
    _face_normal, _v_dot, _project, MESH_VIEW, Flat, PLAYER_PAL, REMAP_LO, REMAP_HI, SHADOW_IDX,
    TRANSPARENT_IDX, SS, Mesh, PV_CELL, PV_CELL_DARK, PALE_STEEL, LEGACY_GRAY, SUN_GOLD, dim, mix,
    render_shadow_mask, save_pngsheet,
)

# ---------------------------------------------------------------------------
# The stock-style vehicle renderer
# ---------------------------------------------------------------------------

BLACK = 12
GREYS = [12, 143, 142, 141, 140, 139, 138, 137, 136, 135, 134, 133, 132, 131, 130, 129]
BODY = [i for i in range(1, 256) if not (REMAP_LO <= i <= REMAP_HI) and i != SHADOW_IDX and i not in (1, 2, 3, 4, 5, 6, 8, 9, 10, 11)]

def lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]

def nearest(c, pool):
    return min(pool, key=lambda i: G._d2(c, PLAYER_PAL[i]))

def h(x, y, k=0):
    v = (x * 73856093) ^ (y * 19349663) ^ (k * 83492791)
    v = (v ^ (v >> 13)) * 1274126177 & 0xffffffff
    return (v >> 8) & 0xff

_L = (-0.6, -0.2, 0.77)
_LN = sum(c * c for c in _L) ** 0.5
VLIGHT = tuple(c / _LN for c in _L)

def light(n):
    return max(0.0, _v_dot(n, VLIGHT))

def faces_ids(mesh, w, ox, oy, deg):
    """Draw every visible face at SS with a unique id colour; return the id image and the face table."""
    img = Image.new("RGB", (w * SS, w * SS), (0, 0, 0))
    d = ImageDraw.Draw(img)
    table = [None]
    out = []
    for verts, color, order, accent in mesh._oriented(deg):
        n = _face_normal(verts)
        if _v_dot(n, MESH_VIEW) <= 0.015:
            continue
        depth = sum(_v_dot(p, MESH_VIEW) for p in verts) / len(verts)
        table.append((color, accent, light(n), n, order))
        fid = len(table) - 1
        pts = [(x * SS, y * SS) for x, y in (_project(p, ox, oy) for p in verts)]
        out.append(((order, depth), pts, fid))
    out.sort(key=lambda t: t[0])
    for _, pts, fid in out:
        col = (fid & 255, fid >> 8, 255)
        d.polygon(pts, fill=col, outline=col)
    return img, table

def ramp_index(s):
    # s: 0 (unlit) .. 1 (full light) -> remap index, 80 on a lit top down to 93 turned away.
    t = min(1.0, max(0.0, s / 0.77))
    t = t ** 0.85
    return 93 - round(t * 13)

def vehicle_indexed(mesh, w, oy_shift, deg, noise=True, contour=True, frame_key=0, offset=0):
    ox, oy = w // 2, w // 2 + oy_shift
    ids, table = faces_ids(mesh, w, ox, oy, deg)
    px = ids.load()
    grid = [[0] * w for _ in range(w)]
    mix_ = [[None] * w for _ in range(w)]
    for y in range(w):
        for x in range(w):
            cnt = {}
            for yy in range(SS):
                for xx in range(SS):
                    r, g, b = px[x * SS + xx, y * SS + yy]
                    f = r | (g << 8) if b == 255 else 0
                    wgt = 1
                    if f and table[f][4] >= 2:
                        wgt = 2   # small detail parts (lamps, pods, masts) win ties against the hull
                    cnt[f] = cnt.get(f, 0) + wgt
            empty = cnt.pop(0, 0)
            if not cnt or (empty > SS * SS // 2 and max(cnt.values()) < SS * SS * 0.45):
                continue
            grid[y][x] = max(cnt.items(), key=lambda kv: kv[1])[0]
            mix_[y][x] = cnt
    out = [[TRANSPARENT_IDX] * w for _ in range(w)]
    for y in range(w):
        for x in range(w):
            f = grid[y][x]
            if not f:
                continue
            color, accent, s, n, _o = table[f]
            if isinstance(color, Flat):
                idx = nearest(tuple(color), BODY)
            elif accent:
                # Soft edges: a pixel shared with other team faces takes the coverage-weighted
                # average of their ramp positions instead of the majority face's.
                tot = pos = 0.0
                for ff, c in mix_[y][x].items():
                    if table[ff][1] and not isinstance(table[ff][0], Flat):
                        tot += c
                        pos += c * (ramp_index(table[ff][2]) + offset)
                idx = round(pos / tot) if tot else ramp_index(s) + offset
                if noise:
                    v = h(x, y, frame_key)
                    if v < 22: idx += 1
                idx = max(REMAP_LO, min(REMAP_HI, idx))
            else:
                col = G._shaded(color, G.MESH_AMBIENT + (1 - G.MESH_AMBIENT) * s)
                sat = max(col) - min(col)
                if sat < 28:
                    # Soft edges for the grey parts too: average the tones of the grey faces sharing the pixel.
                    tot = acc = 0.0
                    for ff, c in mix_[y][x].items():
                        cc, aa, ss_ = table[ff][0], table[ff][1], table[ff][2]
                        if aa or isinstance(cc, Flat):
                            continue
                        L = lum(cc) * (0.45 + 0.75 * ss_)
                        tot += c
                        acc += c * (120 + (L - 120) * 1.3)
                    L = acc / tot if tot else lum(col)
                    idx = nearest((L, L, L), GREYS)
                else:
                    idx = nearest(col, BODY)
            out[y][x] = idx
    if contour:
        # Lower contour on every pixel with nothing under it, and a darker right edge.
        res = [row[:] for row in out]
        for y in range(w):
            for x in range(w):
                if out[y][x] == TRANSPARENT_IDX:
                    continue
                below = out[y + 1][x] if y + 1 < w else TRANSPARENT_IDX
                right = out[y][x + 1] if x + 1 < w else TRANSPARENT_IDX
                if below == TRANSPARENT_IDX:
                    i = out[y][x]
                    # Soft contour: a dark shade of the team colour, black only under dark parts.
                    res[y][x] = min(REMAP_HI, max(i + 5, 93)) if REMAP_LO <= i <= REMAP_HI else (BLACK if i in GREYS[:4] else 142)
                elif right == TRANSPARENT_IDX:
                    i = out[y][x]
                    res[y][x] = min(REMAP_HI, i + 2) if REMAP_LO <= i <= REMAP_HI else i
        out = res
    return out


def pv_strip(m, x0, x1, y0, y1, z):
    """The Consortium's deck strip: a small photovoltaic field with one
    mullion, unshaded (Flat) so it stays dark blue under the light."""
    deck = mix(PALE_STEEL, LEGACY_GRAY, 0.15)
    m.box(x0 - 0.25, y0 - 0.25, z - 0.3, x1 + 0.25, y1 + 0.25, z, dim(deck, 0.25), shadow=False, order=1)
    m.quad((x0, y0, z + 0.02), (x1, y0, z + 0.02), (x1, y1, z + 0.02), (x0, y1, z + 0.02), PV_CELL, order=2)
    ym = (y0 + y1) / 2
    m.quad((x0, ym - 0.2, z + 0.04), (x1, ym - 0.2, z + 0.04), (x1, ym + 0.2, z + 0.04), (x0, ym + 0.2, z + 0.04),
           PV_CELL_DARK, order=3)


def stretched(m, ky):
    """Lengthen a model along its own axis. Stock RA's tanks are long and
    narrow - about 2:1 seen side on - and under the 2:1 ground foreshortening
    a hull modelled at true proportions reads short beside them; the stretch is
    applied to the whole vehicle, turret included, so they stay one model."""
    out = Mesh()
    out.faces = [([(x, y * ky, z) for x, y, z in verts], color, order, accent)
                 for verts, color, order, accent in m.faces]
    out.solids = [[(x, y * ky, z) for x, y, z in solid] for solid in m.solids]
    return out


STRETCH = 1.3


def scaled(m, k):
    out = Mesh()
    out.faces = [([(x * k, y * k, z * k) for x, y, z in v], c, o, a) for v, c, o, a in m.faces]
    out.solids = [[(x * k, y * k, z * k) for x, y, z in s] for s in m.solids]
    return out


# ---------------------------------------------------------------------------
# Materials and parts
# ---------------------------------------------------------------------------

TEAM = SUN_GOLD
TRACK = (0x36, 0x38, 0x3A)
HUB = (0x58, 0x5A, 0x5C)
GUN = (0x4A, 0x4C, 0x4E)
RING = (0x1C, 0x1C, 0x1E)
BRICK = (0x74, 0x78, 0x7A)      # Assembly add-on armour, grey
SLAT = (0x2C, 0x2E, 0x30)
LAMP = Flat((0xEC, 0xEC, 0xEC))  # fixed pale white running light
POD = (0x50, 0x54, 0x56)


def facet(m, bot, top, z0, z1, color=TEAM, accent=True, order=0, shadow=True, cap=True, band=0.0):
    """A faceted solid: CCW outline `bot` at z0 (a vertical band up to z0+band),
    narrowing to outline `top` at z1. Every face is a flat plate."""
    zb = z0 + band
    n = len(bot)
    if shadow:
        m.solids.append([(x, y, z0) for x, y in bot] + [(x, y, z1) for x, y in top])
    for i in range(n):
        (ax, ay), (bx, by) = bot[i], bot[(i + 1) % n]
        if band > 0:
            m.quad((ax, ay, z0), (bx, by, z0), (bx, by, zb), (ax, ay, zb), color, order, accent)
        (cx, cy), (dx, dy) = top[(i + 1) % n], top[i]
        m.quad((ax, ay, zb), (bx, by, zb), (cx, cy, z1), (dx, dy, z1), color, order, accent)
    if cap:
        m.poly([(x, y, z1) for x, y in top], color, order, accent)
    return m


def inset(outline, d):
    """Shrink a convex CCW outline toward its centroid by about d."""
    cx = sum(p[0] for p in outline) / len(outline)
    cy = sum(p[1] for p in outline) / len(outline)
    out = []
    for x, y in outline:
        dx, dy = x - cx, y - cy
        L = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        out.append((x - dx / L * d, y - dy / L * d))
    return out


def tracks(m, x_in, x_out, y0, y1, z, wheels=4, track=None, hub=None):
    TRACK_ = TRACK if track is None else track
    HUB_ = HUB if hub is None else hub
    for side in (-1, 1):
        xa, xb = sorted((side * x_in, side * x_out))
        # Track run with chamfered ends: a faceted solid, not a brick.
        m.box(xa, y0 + 0.8, 0, xb, y1 - 0.8, z, TRACK_, top=TRACK_)
        m.quad((xa, y1 - 0.8, 0.6), (xb, y1 - 0.8, 0.6), (xb, y1, z * 0.75), (xa, y1, z * 0.75), TRACK_)
        m.quad((xb, y0 + 0.8, 0.6), (xa, y0 + 0.8, 0.6), (xa, y0, z * 0.75), (xb, y0, z * 0.75), TRACK_)
        hx = side * x_out
        step = (y1 - y0 - 3.0) / max(1, wheels - 1)
        for k in range(wheels):
            wy = y0 + 1.5 + k * step
            m.box(min(hx, hx + side * 0.3), wy - 0.8, 0.4, max(hx, hx + side * 0.3), wy + 0.8, z - 0.7,
                  HUB_, order=1, shadow=False)


def skirt(m, x, y0, y1, z0, z1):
    """Faceted team-coloured skirt plate over a track run (both sides)."""
    for side in (-1, 1):
        xa, xb = sorted((side * (x - 0.1), side * (x + 0.4)))
        m.box(xa, y0, z0, xb, y1, z1, TEAM, order=1, shadow=False, accent=True)


def gun(m, x, y0, y1, z, r, brake=0.0, sleeve=1.8):
    m.strut((x, y0, z), (x, y1, z), r, GUN, cap=RING, shadow=False)
    m.strut((x, y0, z), (x, y0 + sleeve, z), r * 1.45, GUN, cap=GUN, shadow=False)
    if brake:
        m.strut((x, y1 - brake, z), (x, y1 + 0.2, z), r * 1.6, GUN, cap=RING, shadow=False)


def gun_pod(m, x, y, z, s=1.0):
    """Remote weapon station on the turret roof: a small box and a short barrel."""
    m.box(x - 0.8 * s, y - 0.9 * s, z, x + 0.8 * s, y + 0.7 * s, z + 1.1 * s, POD, top=POD, order=2, shadow=False)
    m.strut((x, y + 0.6 * s, z + 0.6 * s), (x, y + 2.6 * s, z + 0.6 * s), 0.35 * s, GUN, shadow=False, order=2)


def mast(m, x, y, z, h):
    m.strut((x, y, z), (x, y, z + h), 0.55, GUN, cap=GUN, shadow=False, order=2)
    m.box(x - 0.8, y - 0.6, z + h, x + 0.8, y + 0.6, z + h + 1.0, POD, top=LAMP, order=2, shadow=False)


def lamp_strip(m, x0, x1, y, z):
    m.box(x0, y, z, x1, y + 0.3, z + 1.1, LAMP, top=LAMP, order=2, shadow=False)


def ring(m, r, z, cy=0.0):
    m.prism(0, cy, z, z + 0.08, r, RING, sides=16, top=RING, order=1, shadow=False)


def bricks(m, x0, x1, y0, y1, z, cols, rows, h=0.7):
    """Add-on armour bricks (Assembly) laid on a top surface."""
    w = (x1 - x0) / cols
    d = (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            m.box(x0 + i * w + 0.15, y0 + j * d + 0.15, z, x0 + (i + 1) * w - 0.15, y0 + (j + 1) * d - 0.15,
                  z + h, BRICK, top=BRICK, order=1, shadow=False)


def side_bricks(m, x, y0, y1, z0, z1, n):
    """A row of bricks on both flanks of a turret."""
    d = (y1 - y0) / n
    for side in (-1, 1):
        xa, xb = sorted((side * x, side * (x + 0.6)))
        for j in range(n):
            m.box(xa, y0 + j * d + 0.15, z0, xb, y0 + (j + 1) * d - 0.15, z1, BRICK, top=BRICK, order=1,
                  shadow=False)


def slat_cage(m, x0, x1, y, z0, z1, bars):
    """Slat armour across the hull rear: a dark frame with lighter bars."""
    m.box(x0, y - 1.0, z0, x1, y, z1, SLAT, top=SLAT, order=1)
    step = (x1 - x0) / bars
    for k in range(bars + 1):
        bx = x0 + k * step
        m.box(bx - 0.25, y - 1.15, z0, bx + 0.25, y - 0.95, z1 + 0.1, BRICK, top=BRICK, order=2, shadow=False)


# --- Consortium -----------------------------------------------------------

def light_hull():
    m = Mesh()
    tracks(m, 3.2, 5.0, -7.6, 7.6, 2.4)
    skirt(m, 5.0, -6.6, 6.6, 1.3, 2.6)
    bot = [(-3.4, -7.2), (3.4, -7.2), (3.4, 5.0), (1.8, 8.0), (-1.8, 8.0), (-3.4, 5.0)]
    top = [(-2.3, -6.6), (2.3, -6.6), (2.3, 3.4), (1.0, 5.4), (-1.0, 5.4), (-2.3, 3.4)]
    facet(m, bot, top, 1.0, 3.6, band=1.0)
    pv_strip(m, -1.5, 1.5, -6.0, -4.0, 3.6)
    ring(m, 2.8, 3.6)
    lamp_strip(m, -1.6, 1.6, 7.7, 2.0)
    return m


def light_turret():
    m = Mesh()
    bot = [(-2.0, -2.8), (2.0, -2.8), (2.9, 0.0), (1.1, 3.0), (-1.1, 3.0), (-2.9, 0.0)]
    facet(m, bot, inset(bot, 0.8), 3.6, 5.6, shadow=False, band=0.6)
    gun(m, 0.0, 2.6, 9.4, 4.7, 0.5, sleeve=1.6)
    gun_pod(m, -0.9, -1.0, 5.6, 0.8)
    return m


def medium_hull():
    m = Mesh()
    tracks(m, 3.8, 6.0, -8.8, 8.8, 2.8, wheels=5)
    skirt(m, 6.0, -7.8, 7.8, 1.4, 3.0)
    bot = [(-4.0, -8.4), (4.0, -8.4), (4.0, 6.0), (2.2, 9.4), (-2.2, 9.4), (-4.0, 6.0)]
    top = [(-2.9, -7.6), (2.9, -7.6), (2.9, 4.0), (1.3, 6.2), (-1.3, 6.2), (-2.9, 4.0)]
    facet(m, bot, top, 1.1, 4.2, band=1.3)
    pv_strip(m, -2.2, 2.2, -7.0, -4.4, 4.2)
    ring(m, 3.7, 4.2, -0.2)
    lamp_strip(m, -2.0, 2.0, 9.1, 2.4)
    return m


def medium_turret():
    m = Mesh()
    bot = [(-3.0, -3.8), (3.0, -3.8), (3.6, -0.6), (1.4, 3.6), (-1.4, 3.6), (-3.6, -0.6)]
    facet(m, bot, inset(bot, 1.0), 4.2, 6.2, shadow=False)
    gun(m, 0.0, 3.0, 11.4, 5.1, 0.58, brake=1.2, sleeve=2.0)
    gun_pod(m, 1.2, -1.2, 6.2)
    mast(m, -1.8, -3.0, 6.2, 2.4)
    return m


JEEP_MOUNT_DZ = 3.0 / 1.15


def ranger_hull():
    m = Mesh()
    for sx in (-1, 1):
        for wy in (-4.8, 4.8):
            xa, xb = sorted((sx * 2.4, sx * 3.8))
            m.prism((xa + xb) / 2, wy, 0, 2.6, 1.5, TRACK, sides=8, top=TRACK)
            m.box(min(sx * 3.8, sx * 3.95), wy - 0.6, 0.7, max(sx * 3.8, sx * 3.95), wy + 0.6, 1.9, HUB,
                  order=1, shadow=False)
    # Lower body: a faceted tub with a sloped nose.
    bot = [(-3.3, -7.2), (3.3, -7.2), (3.3, 4.4), (2.0, 7.8), (-2.0, 7.8), (-3.3, 4.4)]
    top = [(-2.8, -6.8), (2.8, -6.8), (2.8, 3.6), (1.6, 6.4), (-1.6, 6.4), (-2.8, 3.6)]
    facet(m, bot, top, 1.4, 3.4, band=1.0)
    # Cab: angled armoured box, roof at 5.4.
    cab = [(-2.8, -5.6), (2.8, -5.6), (2.8, 2.0), (-2.8, 2.0)]
    facet(m, cab, [(-2.1, -5.0), (2.1, -5.0), (2.1, 0.6), (-2.1, 0.6)], 3.4, 5.4, cap=True)
    # Windscreen band across the sloped front of the cab.
    m.quad((-2.5, 1.6, 3.8), (2.5, 1.6, 3.8), (1.9, 0.9, 4.9), (-1.9, 0.9, 4.9), PV_CELL_DARK, order=1)
    lamp_strip(m, -1.8, 1.8, 7.5, 2.2)
    return m


def ranger_turret():
    m = Mesh()
    z = 5.4 - JEEP_MOUNT_DZ
    m.prism(0, -1.8, z, z + 1.6, 1.9, TEAM, sides=8, accent=True, shadow=False)
    m.box(-0.9, -2.6, z + 1.6, 0.9, -1.0, z + 2.0, POD, top=POD, order=2, shadow=False)   # hatch
    m.strut((0.4, -1.0, z + 0.9), (0.4, 3.0, z + 0.9), 0.4, GUN, shadow=False, order=2)
    return m


# --- Assembly -------------------------------------------------------------

def heavy_hull():
    m = Mesh()
    tracks(m, 3.9, 6.2, -9.0, 9.0, 3.0, wheels=5)
    skirt(m, 6.2, -8.0, 8.0, 1.5, 3.2)
    bot = [(-4.1, -8.6), (4.1, -8.6), (4.1, 7.6), (3.2, 9.4), (-3.2, 9.4), (-4.1, 7.6)]
    top = [(-3.8, -8.2), (3.8, -8.2), (3.8, 6.0), (2.8, 7.4), (-2.8, 7.4), (-3.8, 6.0)]
    facet(m, bot, top, 1.1, 4.2, band=1.9)
    bricks(m, -2.8, 2.8, 5.2, 7.0, 4.2, 4, 1)
    slat_cage(m, -3.8, 3.8, -8.6, 1.6, 4.0, 5)
    ring(m, 4.0, 4.2, -0.6)
    lamp_strip(m, -2.6, 2.6, 9.1, 2.6)
    return m


def heavy_turret():
    m = Mesh()
    bot = [(-3.6, -4.4), (3.6, -4.4), (3.6, 1.8), (2.4, 3.0), (-2.4, 3.0), (-3.6, 1.8)]
    facet(m, bot, inset(bot, 0.5), 4.2, 6.6, shadow=False)
    side_bricks(m, 3.6, -3.4, 1.6, 4.6, 6.0, 3)
    for bx in (-1.4, 1.4):
        gun(m, bx, 2.6, 11.6, 5.3, 0.5, sleeve=1.6)
    gun_pod(m, 1.6, -2.4, 6.6)
    mast(m, -2.2, -3.6, 6.6, 2.4)
    return m


def mammoth_hull():
    m = Mesh()
    for side in (-1, 1):
        for x_in, x_out in ((5.0, 7.2), (7.3, 9.4)):
            xa, xb = sorted((side * x_in, side * x_out))
            m.box(xa, -12.0, 0, xb, 12.0, 3.6, TRACK, top=TRACK)
        for k in range(6):
            wy = -10.6 + k * 4.24
            hx = side * 9.4
            m.box(min(hx, hx + side * 0.3), wy - 0.8, 0.4, max(hx, hx + side * 0.3), wy + 0.8, 2.8,
                  HUB, order=1, shadow=False)
    skirt(m, 9.4, -11.0, 11.0, 2.0, 4.0)
    bot = [(-5.4, -11.6), (5.4, -11.6), (5.4, 9.6), (4.0, 12.4), (-4.0, 12.4), (-5.4, 9.6)]
    top = [(-5.0, -11.0), (5.0, -11.0), (5.0, 7.6), (3.4, 9.8), (-3.4, 9.8), (-5.0, 7.6)]
    facet(m, bot, top, 1.2, 5.2, band=2.4)
    bricks(m, -3.6, 3.6, 7.4, 9.6, 5.2, 5, 1)
    slat_cage(m, -5.2, 5.2, -11.6, 2.0, 5.0, 7)
    ring(m, 5.4, 5.2, -0.6)
    lamp_strip(m, -3.4, 3.4, 12.1, 3.2)
    return m


def mammoth_turret():
    m = Mesh()
    bot = [(-5.0, -5.6), (5.0, -5.6), (5.0, 2.4), (3.4, 4.2), (-3.4, 4.2), (-5.0, 2.4)]
    facet(m, bot, inset(bot, 0.7), 5.2, 8.2, shadow=False)
    # Angular missile pods on both shoulders, dark launch face with tube mouths.
    for side in (-1, 1):
        xa, xb = sorted((side * 5.0, side * 7.6))
        pod = [(xa, -3.6), (xb, -3.6), (xb, 1.6), (xa, 2.4)] if side > 0 else [(xa, -3.6), (xb, -3.6), (xb, 2.4), (xa, 1.6)]
        facet(m, pod, inset(pod, 0.4), 6.0, 8.4, color=POD, accent=False, shadow=False)
        for tx in (0.8, 1.8):
            cx = side * (5.0 + tx)
            m.box(cx - 0.4, 1.9, 6.8, cx + 0.4, 2.5, 7.8, RING, top=RING, order=2, shadow=False)
    for bx in (-2.0, 2.0):
        gun(m, bx, 3.8, 15.6, 6.8, 0.66, brake=1.4, sleeve=2.4)
    gun_pod(m, 2.2, -3.4, 8.2, 1.1)
    mast(m, -2.6, -4.6, 8.2, 3.0)
    return m


UNITS = {
    "1tnk": (light_hull, light_turret, 24, 2, 1.0),
    "2tnk": (medium_hull, medium_turret, 36, 3, 1.0),
    "jeep": (ranger_hull, ranger_turret, 24, 2, 1.15),
    "3tnk": (heavy_hull, heavy_turret, 36, 3, 1.0),
    "4tnk": (mammoth_hull, mammoth_turret, 48, 4, 1.0),
}


def unit_sheet(name):
    """The 64 indexed frames of one vehicle as a P image strip."""
    hull, turret, size, oy, k = UNITS[name]
    frames = []
    for part in (hull, turret):
        for i in range(32):
            deg = i * 360.0 / 32
            mesh = stretched(scaled(part(), k), STRETCH)
            g = vehicle_indexed(mesh, size, oy, deg, frame_key=i, offset=0 if part is hull else 2)
            if part is hull:
                ox, oyy = size // 2, size // 2 + oy
                sh = render_shadow_mask(lambda sd, w_, h_: mesh.draw_shadow(sd, ox, oyy, deg), size, size).load()
                for y in range(size):
                    for x in range(size):
                        if g[y][x] == TRANSPARENT_IDX and sh[x, y] >= 110:
                            g[y][x] = SHADOW_IDX
            frames.append(g)
    im = Image.new("P", (size * len(frames), size), TRANSPARENT_IDX)
    im.putpalette(G._palette_flat())
    p = im.load()
    for f, g in enumerate(frames):
        for y in range(size):
            for x in range(size):
                p[f * size + x, y] = g[y][x]
    return im, size, len(frames)


# ---------------------------------------------------------------------------
# Tier 3 (issue #158): APC, Artillery, Surge Rocket Launcher
# ---------------------------------------------------------------------------
# The owner asked for softer edges again on these, so their frames skip
# vehicle_indexed's speckle and contour and go through soften(): each team
# and grey pixel is blended with its neighbours of the same material, and the
# contour is lighter. Tracks and wheels are lighter too (TRACK_LIGHT). The
# Artillery (x1.35) and the Surge Rocket Launcher (x1.25) are drawn bigger at
# the owner's request, in 48 px frames (stock 24 and 40).

ROCKET = (0xF0, 0xF0, 0xF0)
CAB = (0x8C, 0x90, 0x94)
WARHEAD = Flat((0x9C, 0x60, 0xC8))
DOOR = (0x22, 0x22, 0x24)
TRACK_LIGHT = (0x4A, 0x4C, 0x4E)
HUB_LIGHT = (0x6C, 0x6E, 0x70)


def plate(m, pts, color, accent=False, order=1):
    m.poly(pts, color, order, accent)
    m.poly(list(reversed(pts)), color, order, accent)

# --- APC (Assembly) --------------------------------------------------------
def apc_body(ramp=0.0):
    m = Mesh()
    tracks(m, 3.9, 5.8, -6.8, 6.8, 2.6, wheels=4, track=TRACK_LIGHT, hub=HUB_LIGHT)
    bot = [(-4.4, -6.8), (4.4, -6.8), (4.4, 3.6), (2.8, 7.4), (-2.8, 7.4), (-4.4, 3.6)]
    top = [(-3.7, -6.3), (3.7, -6.3), (3.7, 2.2), (2.2, 4.2), (-2.2, 4.2), (-3.7, 2.2)]
    facet(m, bot, top, 1.0, 6.4, band=3.0)
    side_bricks(m, 4.4, -5.8, 2.0, 2.2, 3.8, 3)
    bricks(m, -2.6, 2.6, 2.6, 3.9, 6.4, 3, 1, h=0.5)
    m.box(-3.0, -5.6, 6.4, -0.5, -3.4, 6.9, POD, top=POD, order=1, shadow=False)   # hatches
    m.box(0.5, -5.6, 6.4, 3.0, -3.4, 6.9, POD, top=POD, order=1, shadow=False)
    gun_pod(m, 0.0, 0.0, 6.4, 1.0)
    lamp_strip(m, -2.2, 2.2, 7.2, 2.3)
    if ramp > 0:
        a = math.radians(84 * ramp)
        L = 4.2
        y1, z1 = -6.85 - L * math.sin(a), 1.0 + L * math.cos(a)
        m.quad((-2.6, -6.82, 1.1), (2.6, -6.82, 1.1), (2.6, -6.82, 5.2), (-2.6, -6.82, 5.2), DOOR, order=1)
        plate(m, [(-2.6, -6.85, 1.0), (2.6, -6.85, 1.0), (2.6, y1, z1), (-2.6, y1, z1)], TEAM, accent=True, order=2)
    return m

# --- Artillery (Consortium) ------------------------------------------------
def arty_body():
    m = Mesh()
    tracks(m, 2.8, 4.6, -7.4, 7.0, 2.2, track=TRACK_LIGHT, hub=HUB_LIGHT)
    skirt(m, 4.6, -6.4, 6.0, 1.2, 2.4)
    bot = [(-3.2, -7.2), (3.2, -7.2), (3.2, 4.4), (1.6, 7.4), (-1.6, 7.4), (-3.2, 4.4)]
    facet(m, bot, inset(bot, 0.6), 1.0, 3.8, band=1.6)
    mount = [(-2.0, -4.4), (2.0, -4.4), (2.2, -1.4), (1.2, 0.6), (-1.2, 0.6), (-2.2, -1.4)]
    facet(m, mount, inset(mount, 0.5), 3.8, 5.8, shadow=True)
    e = math.radians(26)
    p0 = (0.0, -2.6, 5.2)
    p1 = (0.0, p0[1] + 12.5 * math.cos(e), p0[2] + 12.5 * math.sin(e))
    m.strut(p0, p1, 0.45, GUN, cap=RING, shadow=False, order=1)
    q = (0.0, p0[1] + 2.4 * math.cos(e), p0[2] + 2.4 * math.sin(e))
    m.strut(p0, q, 0.8, GUN, cap=GUN, shadow=False, order=1)
    b0 = (0.0, p1[1] - 1.2 * math.cos(e), p1[2] - 1.2 * math.sin(e))
    m.strut(b0, p1, 0.72, GUN, cap=RING, shadow=False, order=1)
    pv_strip(m, -2.2, 2.2, -6.6, -5.0, 3.8)
    for sx in (-1, 1):
        m.box(sx * 2.6 - 0.8, -8.8, 0.0, sx * 2.6 + 0.8, -8.0, 0.8, HUB_LIGHT, order=1, shadow=False)
    lamp_strip(m, -1.4, 1.4, 7.2, 1.8)
    return m

# --- Surge Rocket Launcher (Assembly) --------------------------------------
def v2rl_body(loaded=True, raised=False):
    m = Mesh()
    for wy in (-7.6, -4.2, 6.4):
        for sx in (-1, 1):
            xa, xb = sorted((sx * 2.6, sx * 4.0))
            m.prism((xa + xb) / 2, wy, 0, 2.4, 1.5, TRACK_LIGHT, sides=8, top=TRACK_LIGHT)
            m.box(min(sx * 4.0, sx * 4.15), wy - 0.6, 0.7, max(sx * 4.0, sx * 4.15), wy + 0.6, 1.8, HUB_LIGHT, order=1, shadow=False)
    bed = [(-3.3, -10.0), (3.3, -10.0), (3.3, 4.6), (-3.3, 4.6)]
    facet(m, bed, inset(bed, 0.3), 1.4, 3.2, band=1.2)
    cab = [(-3.4, 4.6), (3.4, 4.6), (3.4, 8.4), (2.2, 10.2), (-2.2, 10.2), (-3.4, 8.4)]
    ctop = [(-2.6, 5.0), (2.6, 5.0), (2.6, 7.0), (1.6, 8.0), (-1.6, 8.0), (-2.6, 7.0)]
    facet(m, cab, ctop, 1.4, 6.0, band=2.0, color=CAB, accent=False)
    m.quad((-2.8, 8.9, 3.6), (2.8, 8.9, 3.6), (2.0, 7.9, 5.4), (-2.0, 7.9, 5.4), PV_CELL_DARK, order=1)
    bricks(m, -2.0, 2.0, 5.4, 6.6, 6.0, 2, 1, h=0.5)
    mast(m, -1.6, 5.4, 6.0, 1.8)
    lamp_strip(m, -1.8, 1.8, 10.0, 2.4)
    slat_cage(m, -3.2, 3.2, -10.0, 1.6, 3.4, 4)
    # Erector: pivot at the rear of the bed.
    a = math.radians(48 if raised else 6)
    piv = (0.0, -8.6, 3.8)
    def along(d, up=0.0):
        return (0.0, piv[1] + d * math.cos(a) - up * math.sin(a), piv[2] + d * math.sin(a) + up * math.cos(a))
    for sx in (-0.9, 0.9):
        p, q = along(0), along(13.0)
        m.strut((sx, p[1], p[2]), (sx, q[1], q[2]), 0.32, GUN, cap=GUN, order=1)
    m.box(-1.4, -9.4, 3.0, 1.4, -7.8, 4.0, POD, top=POD, order=1)
    if raised:
        k = along(6.0)
        m.strut((0, -2.0, 3.2), (0, k[1], k[2] - 0.3), 0.4, HUB_LIGHT, order=1)
    if loaded:
        b0, b1, b2 = along(0.4, 0.9), along(11.2, 0.9), along(13.6, 0.9)
        m.strut(b0, b1, 0.95, ROCKET, cap=ROCKET, order=2)
        m.strut(b1, b2, 0.8, WARHEAD, cap=WARHEAD, order=2)
        for sx in (-1, 1):
            f0, f1 = along(0.4, 0.9), along(2.2, 0.9)
            m.quad((sx * 0.7, f0[1], f0[2]), (sx * 1.7, f0[1], f0[2]), (sx * 1.7, f1[1], f1[2]), (sx * 0.7, f1[1], f1[2]), TEAM, 2, True)
            m.quad((sx * 1.7, f0[1], f0[2]), (sx * 0.7, f0[1], f0[2]), (sx * 0.7, f1[1], f1[2]), (sx * 1.7, f1[1], f1[2]), TEAM, 2, True)
    return m

def soften(g, w):
    """Softer edges: blend each team pixel's ramp step toward its team
    neighbours, then a light contour (three steps down on the lowest pixel,
    one on the right edge)."""
    lo, hi = 80, 95
    res = [row[:] for row in g]
    for y in range(w):
        for x in range(w):
            i = g[y][x]
            if not (lo <= i <= hi):
                continue
            acc, n = 0.0, 0
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < w and lo <= g[yy][xx] <= hi:
                    acc += g[yy][xx]; n += 1
            if n:
                res[y][x] = round(0.55 * i + 0.45 * acc / n)
    # The grey parts too: blend each grey pixel's luminance with its grey neighbours.
    GL = {i: sum(G.PLAYER_PAL[i]) / 3 for i in GREYS}
    for y in range(w):
        for x in range(w):
            i = g[y][x]
            if i not in GL:
                continue
            acc, n = 0.0, 0
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < w and g[yy][xx] in GL:
                    acc += GL[g[yy][xx]]; n += 1
            if n:
                L = 0.55 * GL[i] + 0.45 * acc / n
                res[y][x] = min(GL, key=lambda k: abs(GL[k] - L))
    out = [row[:] for row in res]
    T = TRANSPARENT_IDX
    for y in range(w):
        for x in range(w):
            i = res[y][x]
            if i == T:
                continue
            below = res[y + 1][x] if y + 1 < w else T
            right = res[y][x + 1] if x + 1 < w else T
            if below == T:
                out[y][x] = min(hi, i + 3) if lo <= i <= hi else (i if i in GREYS[:4] else 142)
            elif right == T and lo <= i <= hi:
                out[y][x] = min(hi, i + 1)
    return out

def soft_frame(mesh, size, oy, deg, key):
    mesh = stretched(mesh, STRETCH)
    g = vehicle_indexed(mesh, size, oy, deg, frame_key=key, noise=False, contour=False)
    g = soften(g, size)
    ox, oyy = size // 2, size // 2 + oy
    sh = render_shadow_mask(lambda sd, w_, h_: mesh.draw_shadow(sd, ox, oyy, deg), size, size).load()
    for y in range(size):
        for x in range(size):
            if g[y][x] == TRANSPARENT_IDX and sh[x, y] >= 110:
                g[y][x] = SHADOW_IDX
    return g

def soft_sheet(specs, size, oy):
    frames = [soft_frame(fn(), size, oy, i * 360.0 / 32, n) for n, (fn, i) in enumerate(specs)]
    im = Image.new("P", (size * len(frames), size), TRANSPARENT_IDX)
    im.putpalette(G._palette_flat())
    p = im.load()
    for f, g in enumerate(frames):
        for y in range(size):
            for x in range(size):
                p[f * size + x, y] = g[y][x]
    return im, len(frames)

def soft_specs(name):
    if name == "apc":
        s = [(lambda: apc_body(), i) for i in range(32)]
        s += [((lambda r=r: apc_body(r)), 28) for r in (1 / 3, 2 / 3, 1.0)]
        s += [((lambda r=r: apc_body(r)), 4) for r in (1.0, 0.5, 0.0)]
        return s, 24, 2
    if name == "arty":
        return [((lambda: scaled(arty_body(), 1.35)), i) for i in range(32)], 48, 4
    V = lambda *a: scaled(v2rl_body(*a), 1.25)
    s = [(lambda: V(True), i) for i in range(32)] + [(lambda: V(False), i) for i in range(32)]
    s += [(lambda: V(True, True), i) for i in range(0, 32, 4)] + [(lambda: V(False, True), i) for i in range(0, 32, 4)]
    return s, 48, 5


def main():
    for name in UNITS:
        im, size, n = unit_sheet(name)
        save_pngsheet(im, name + ".png", size, size, n, indexed=True)
    for name in ("apc", "arty", "v2rl"):
        specs, size, oy = soft_specs(name)
        im, n = soft_sheet(specs, size, oy)
        save_pngsheet(im, name + ".png", size, size, n, indexed=True)
    print("done")


if __name__ == "__main__":
    main()
