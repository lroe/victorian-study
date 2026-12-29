"""Fullscreen CRT bezel + shared cool-silver bezel lighting (ported from fullscreen.html).

Used in two places so the TV camera push-in feels like ONE continuous bezel:
1. `draw_tv_fullscreen_frame` renders the 480x270 fullscreen bezel overlay.
2. `draw_room_tv_bezel` renders the exact same bezel design, zone-scaled, around the
   room TV's 192x108 screen (210x118 outer box). When the camera zooms into that box
   (x2.286) the room bezel matches the fullscreen bezel geometry zone-for-zone.

Geometry note: the cavity (440 x 246) and the room bezel box (210 x 118) share margins
20/480 & 12/270  <->  9/210 & 5/118, so the zoomed room bezel lines up with the
fullscreen bezel (20px left/right, 12px top/bottom) within ~0.6px.
"""

import math
from palette import PixelCanvas

# Inner CRT cavity bounding rect at 480x270 (cavity is slightly bowed inside this box)
TV_FS_SCREEN = {'x': 20, 'y': 12, 'width': 440, 'height': 246, 'aspect_ratio': '16:9'}
# Room-level bezel outer box around the 192x108 room TV screen (x:243..452, y:37..154)
ROOM_BEZEL_BOX = {'x': 243, 'y': 37, 'width': 210, 'height': 118}

# 14-tone cool brushed metallic silver palette (identical to fullscreen.html)
PALETTE = [
    (11, 13, 18),     # 0: deepest crevice / gasket black
    (20, 23, 30),     # 1: dark rubber inner lip
    (32, 37, 46),     # 2: very dark steel shadow
    (48, 54, 66),     # 3: deep slate shadow
    (67, 74, 88),     # 4: dark brushed silver
    (87, 95, 110),    # 5: mid-dark silver
    (110, 118, 133),  # 6: steel grey
    (133, 141, 155),  # 7: muted silver
    (156, 164, 177),  # 8: classic CRT silver base
    (176, 184, 196),  # 9: light silver
    (195, 203, 214),  # 10: bright brushed silver
    (213, 220, 229),  # 11: high sheen silver
    (229, 235, 242),  # 12: crisp rim highlight
    (245, 249, 253),  # 13: specular glint
]

BAYER4 = [
    [0, 8, 2, 10],
    [12, 4, 14, 6],
    [3, 11, 1, 9],
    [15, 7, 13, 5],
]

LX, LY = -0.62, -0.78


def _clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def _imul(a, b):
    return ((int(a) & 0xFFFFFFFF) * (int(b) & 0xFFFFFFFF)) & 0xFFFFFFFF


def _hash(x, y):
    """Exact port of the JS hash() used in fullscreen.html (unsigned 32-bit math)."""
    x = int(math.floor(x))
    y = int(math.floor(y))
    n = (_imul(x, 374761393) + _imul(y, 668265263)) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) & 0xFFFFFFFF
    n = _imul(n, 1274126177)
    return ((n ^ (n >> 16)) & 0xFFFFFFFF) / 4294967295.0


def _dither_index(val, x, y):
    scaled = _clamp(val, 0.0, 1.0) * (len(PALETTE) - 1)
    base = int(math.floor(scaled))
    frac = scaled - base
    threshold = (BAYER4[y & 3][x & 3] + 0.5) / 16.0
    return int(_clamp(base + (1 if frac > threshold else 0), 0, len(PALETTE) - 1))


def _geom(W, H, ml, mt, R):
    sx0, sy0 = ml, mt
    sx1, sy1 = W - ml, H - mt
    halfW = (sx1 - sx0) / 2.0
    halfH = (sy1 - sy0) / 2.0
    cx = (sx0 + sx1) / 2.0
    cy = (sy0 + sy1) / 2.0
    return dict(W=W, H=H, ml=ml, mt=mt, sx0=sx0, sy0=sy0, sx1=sx1, sy1=sy1,
                halfW=halfW, halfH=halfH, cx=cx, cy=cy, R=float(R))


# Fullscreen geometry: 480x270, margins 20 / 12, corner radius 16
def _geom_full():
    return _geom(480, 270, 20, 12, 16)


# Room TV bezel geometry: 210x118, margins 9 / 5, corner radius 7  (≈ fullscreen / 2.286)
def _geom_room():
    return _geom(210, 118, 9, 5, 7)


ROOM_ZONE_SCALE = 1.0 / (480.0 / 210.0)   # 0.4375 → zone widths scale so zoomed room bezel == fullscreen


def _cavity_c(g, ux, uy):
    """Curved CRT cavity signed distance + outward normal at continuous point (ux, uy)."""
    halfW, halfH, cx, cy, R = g['halfW'], g['halfH'], g['cx'], g['cy'], g['R']
    px = ux - cx
    py = uy - cy
    nx = _clamp(px / halfW, -1.2, 1.2)
    ny = _clamp(py / halfH, -1.2, 1.2)
    bowX = min(1.0, nx * nx)
    bowY = min(1.0, ny * ny)
    pinchX = bowY * 2.0
    pinchY = bowX * 1.6
    dx = abs(px) + pinchX - (halfW - R)
    dy = abs(py) + pinchY - (halfH - R)
    qx = max(dx, 0.0)
    qy = max(dy, 0.0)
    d = math.hypot(qx, qy) + min(max(dx, dy), 0.0) - R
    nX = nY = 0.0
    if dx > 0 or dy > 0:
        ln = math.hypot(qx, qy) or 1.0
        nX = (qx / ln) * (1.0 if px >= 0 else -1.0)
        nY = (qy / ln) * (1.0 if py >= 0 else -1.0)
    elif dx > dy:
        nX = 1.0 if px >= 0 else -1.0
    else:
        nY = 1.0 if py >= 0 else -1.0
    return d, nX, nY, nx, ny, px, py, dx, dy


def _cavity(g, x, y):
    """Integer-friendly wrapper: pixel (x,y) center in local coords."""
    return _cavity_c(g, x + 0.5, y + 0.5)


def _bezel_tone_c(ux, uy, g, S, smooth=False):
    """Continuous bezel illumination (0..1) at local point (ux, uy), or None inside the cavity.
    smooth=True omits the per-pixel brushed grain & scratches (used for the room-scale supersampled mini bezel)."""
    W, H = g['W'], g['H']
    lx = int(math.floor(ux))
    ly = int(math.floor(uy))
    d, nX, nY, nx, ny, px, py, dx, dy = _cavity_c(g, ux, uy)
    if d < 0:
        return None
    outer_edge = min(lx, ly, W - 1 - lx, H - 1 - ly)
    if smooth:
        # smooth lighting sampled continuously (no hash grain / micro scratches)
        gradX = 1.0 - ux / float(W)
        gradY = 1.0 - uy / float(H)
        grain = 0.0
    else:
        row_streak = (_hash(math.floor(lx / 7), ly) - 0.5) * 0.09
        fine_grain = (_hash(lx, ly) - 0.5) * 0.045
        grain = row_streak + fine_grain
    tone = 0.55
    dd = d / S

    if dd < 1.35:
        bounce = _clamp((nX * LX + nY * LY) * -0.5 + 0.5, 0.0, 1.0)
        tone = 0.02 + bounce * 0.07
    elif dd < 2.2:
        bounce = _clamp(-(nX * LX + nY * LY), 0.0, 1.0)
        tone = 0.09 + bounce * 0.16
    elif dd < 7.2:
        t = (dd - 2.2) / 5.0
        slope_light = (-nX) * LX + (-nY) * LY
        tone = 0.44 + slope_light * 0.36 + t * 0.13 + grain * 0.7
        if 4.2 < dd < 5.05 and slope_light > 0.25:
            tone += 0.10
        if t < 0.2:
            tone -= (0.2 - t) * 0.55
    elif dd < 9.0:
        ridge_light = nX * LX + nY * LY
        tone = 0.74 + ridge_light * 0.20 + grain * 0.4
        if ridge_light > 0.45 and dd < 8.1:
            tone = 0.96
        elif ridge_light < -0.55 and dd >= 8.0:
            tone -= 0.18
    elif dd < 10.2:
        lit = nX * LX + nY * LY
        tone = 0.34 if lit < 0 else 0.46
    else:
        gradX = 1.0 - ux / float(W)
        gradY = 1.0 - uy / float(H)
        sheen = gradX * 0.18 + gradY * 0.24
        band = math.sin((ux * 0.012 + uy * 0.022) * math.pi) * 0.06
        tone = 0.48 + sheen + band + grain
        if dd < 11.4 and (nX * LX + nY * LY) >= -0.1:
            tone += 0.14
        if outer_edge == 3:
            tone -= 0.22
        elif outer_edge == 4:
            tone += 0.10
        elif outer_edge == 1:
            tone = 0.80 if (lx < W / 2.0 or ly < H / 2.0) else 0.32
        elif outer_edge == 0:
            tone = 0.12
        corner_dist = abs(abs(px) - g['halfW'] - (abs(py) - g['halfH']))
        if dx > S and dy > S and corner_dist < 0.85 * S and outer_edge > 2:
            tone -= 0.21
        elif dx > S and dy > S and 0.85 * S <= corner_dist < 1.8 * S and outer_edge > 2:
            tone += 0.11
        if not smooth and _hash(math.floor(lx / 3), ly) > 9965 / 10000.0 and outer_edge > 4:
            tone += 0.12 if _hash(lx, ly * 3) > 0.5 else -0.12
    return _clamp(tone, 0.0, 1.0)


def _bezel_color(x, y, g, S, ox=0, oy=0):
    """RGBA (opaque) for integer pixel on the fullscreen bezel (dithered); None inside cavity."""
    lx, ly = x - ox, y - oy
    tone = _bezel_tone_c(lx + 0.5, ly + 0.5, g, S, smooth=False)
    if tone is None:
        return None
    r, gg, b = PALETTE[_dither_index(tone, lx, ly)]
    return (r, gg, b, 255)


def draw_room_tv_bezel(c: PixelCanvas, bx=0, by=0):
    """Exact 210x118 room-scale replica generated directly from the 480x270 fullscreen.html bezel
    so color balance, corner bow, bevels, and highlights match 100% seamlessly during zoom-in."""
    from PIL import Image
    import numpy as np

    fs = PixelCanvas(480, 270)
    draw_tv_fullscreen_frame(fs)
    # Use clean area-box downsampling strictly for the opaque metallic bezel (keep cavity crisp!)
    arr = fs.buf.copy()
    # Mask out subtle semi-transparent glare inside cavity before resizing so glass stays spotless
    arr[arr[..., 3] < 245, 3] = 0
    arr[arr[..., 3] < 245, :3] = 0
    # Premultiply RGB by alpha so edges don't darken with black
    rgb_f = arr[..., :3].astype(np.float32) * (arr[..., 3:4].astype(np.float32) / 255.0)
    a_f = arr[..., 3:4].astype(np.float32)
    prem = np.concatenate([rgb_f, a_f], axis=2).astype(np.uint8)
    small = np.array(Image.fromarray(prem, mode='RGBA').resize((210, 118), Image.Resampling.BOX))
    sa = small[..., 3].astype(np.float32)
    for ly in range(118):
        for lx in range(210):
            if sa[ly, lx] < 120:
                continue
            inv = 255.0 / max(1.0, sa[ly, lx])
            r = min(255, int(round(small[ly, lx, 0] * inv)))
            gg = min(255, int(round(small[ly, lx, 1] * inv)))
            b = min(255, int(round(small[ly, lx, 2] * inv)))
            # Snap cleanly onto nearest tone in the exact 14-tone fullscreen.html palette!
            best = min(PALETTE, key=lambda p: (p[0] - r) ** 2 + (p[1] - gg) ** 2 + (p[2] - b) ** 2)
            c.px(bx + lx, by + ly, (best[0], best[1], best[2], 255))


def draw_tv_fullscreen_frame(c: PixelCanvas):
    """Render the fullscreen.html-style cool brushed-silver bezel over a transparent cavity."""
    W, H = c.w, c.h
    g = _geom_full()
    sx0, sy0, halfW, halfH = g['sx0'], g['sy0'], g['halfW'], g['halfH']
    show_glare = True

    for y in range(H):
        for x in range(W):
            col = _bezel_color(x, y, g, 1.0)
            if col is not None:
                c.px(x, y, col)
                continue

            # ---- inside the glass cavity: transparent + inner shadow + pixel glare ----
            d, nX, nY, nx, ny, px, py, dx, dy = _cavity(g, x, y)
            depth_in = -d
            if depth_in < 3.5:
                b = BAYER4[y & 3][x & 3] / 16.0
                if depth_in < 1.3:
                    c.px(x, y, (4, 6, 10, 210))
                elif depth_in < 2.3 and b < 0.7:
                    c.px(x, y, (4, 6, 10, 120))
                elif b < 0.35:
                    c.px(x, y, (4, 6, 10, 65))
            elif show_glare:
                diag = (x / float(W)) + (y / float(H))
                band1 = abs(diag - 0.34)
                band2 = abs(diag - 0.41)
                in_tl = (x - sx0) < halfW * 0.72 and (y - sy0) < halfH * 0.72
                if in_tl and (band1 < 0.022 or band2 < 0.01):
                    b = (BAYER4[y & 3][x & 3] + 0.5) / 16.0
                    if b < (0.32 if band1 < 0.022 else 0.22):
                        c.px(x, y, (220, 238, 255, 22))
                if 4 < depth_in < 7 and px < -halfW * 0.55 and py < -halfH * 0.55:
                    spec = max(0.0, -(nX * LX + nY * LY))
                    b = (BAYER4[y & 3][x & 3] + 0.5) / 16.0
                    if spec > 0.78 and b < 0.32:
                        c.px(x, y, (230, 242, 255, 38))


def draw_tv_fullscreen_glass_bg(c: PixelCanvas):
    """Unlit convex sage-grey CRT glass (behind the bezel overlay when the TV is off)."""
    W, H = c.w, c.h
    g = _geom_full()
    crt = [
        (38, 43, 39), (51, 57, 52), (67, 74, 67), (83, 91, 82),
        (100, 108, 97), (117, 125, 113), (139, 147, 134), (174, 181, 167),
        (204, 210, 195),
    ]
    for y in range(H):
        for x in range(W):
            d, nX, nY, nx, ny, px, py, dx, dy = _cavity(g, x, y)
            if d >= 0:
                c.px(x, y, (14, 16, 15, 255))
                continue
            d_c = math.sqrt((nx + 0.16) ** 2 * 0.40 + (ny + 0.20) ** 2 * 0.62)
            lum = 0.66 - d_c * 0.38
            if nx < 0.05 and ny < 0.35:
                cd = math.hypot((nx + 0.16) * 0.98, (ny + 0.06) * 1.08)
                ring = math.exp(-((cd - 0.70) / 0.055) ** 2)
                fade = max(0.0, min(1.0, (-0.10 - (nx + ny * 0.7)) / 0.55))
                lum += ring * fade * 0.34
            if ny > 0.45 and nx < -0.35:
                g2 = max(0.0, 1.0 - abs((nx + 0.64) * 0.8 + (ny - 0.74)) / 0.09)
                lum += g2 * 0.10
            if y % 2 == 0:
                lum -= 0.022
            b = BAYER4[y & 3][x & 3]
            pos = max(0.0, min(0.999, lum + (b - 0.5) * 0.055)) * (len(crt) - 1)
            r, gg, bb = crt[int(pos)]
            c.px(x, y, (r, gg, bb, 255))


def render_preview(outdir='/tmp/opencode/cam'):
    import os
    frame = PixelCanvas(480, 270)
    draw_tv_fullscreen_frame(frame)
    glass = PixelCanvas(480, 270)
    draw_tv_fullscreen_glass_bg(glass)
    frame.to_image().save(os.path.join(outdir, 'tv_frame_fullscreen.png'))
    glass.to_image().save(os.path.join(outdir, 'tv_fullscreen_glass.png'))
    comp = glass.to_image().copy()
    comp.alpha_composite(frame.to_image())
    comp.save(os.path.join(outdir, 'tv_fullscreen_comp.png'))


if __name__ == '__main__':
    render_preview()
