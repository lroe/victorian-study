"""Fullscreen CRT bezel frame for the TV Focus camera (480x270 native pixel art).

Ported from the hand-authored `fullscreen.html` procedural bezel so the viewer's
fullscreen TV mode uses the same signature look:
- 14-tone cool brushed-silver palette with 4x4 Bayer ordered dithering
- deterministic horizontal brushed-aluminum grain & micro-scratches
- curved CRT screen cavity (edge bow + rounded corners)
- layered zones: dark rubber gasket -> recessed shadow -> sloped inner chamfer ->
  crisp bevel ridge -> engraved groove -> brushed silver face with sheen bands,
  outer molding grooves and mitered corner seams
- soft pixel glass glare baked into the cavity
"""

import math
from palette import PixelCanvas

# Inner CRT cavity bounding rect at 480x270 (cavity is slightly bowed inside this box)
TV_FS_SCREEN = {'x': 20, 'y': 14, 'width': 440, 'height': 242, 'aspect_ratio': '16:9'}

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


# ---- geometry shared by frame & glass --------------------------------------
def _geom(W=480, H=270):
    marginL = _clamp(int(math.floor(W * 0.042)), 14, 22)
    marginR = marginL
    marginT = _clamp(int(math.floor(H * 0.055)), 14, 20)
    marginB = marginT
    sx0, sy0 = marginL, marginT
    sx1, sy1 = W - marginR, H - marginB
    halfW = (sx1 - sx0) / 2.0
    halfH = (sy1 - sy0) / 2.0
    cx = (sx0 + sx1) / 2.0
    cy = (sy0 + sy1) / 2.0
    R = _clamp(int(math.floor(min(halfW, halfH) * 0.14)), 8, 18)
    return dict(W=W, H=H, sx0=sx0, sy0=sy0, sx1=sx1, sy1=sy1,
                halfW=halfW, halfH=halfH, cx=cx, cy=cy, R=float(R))


def _cavity(g, x, y):
    """Curved CRT cavity signed distance + outward normal (port of fullscreen.html)."""
    halfW, halfH, cx, cy, R = g['halfW'], g['halfH'], g['cx'], g['cy'], g['R']
    px = x + 0.5 - cx
    py = y + 0.5 - cy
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


def draw_tv_fullscreen_frame(c: PixelCanvas):
    """Render the fullscreen.html-style cool brushed-silver bezel over a transparent cavity."""
    W, H = c.w, c.h
    g = _geom(W, H)
    sx0, sy0, halfW, halfH = g['sx0'], g['sy0'], g['halfW'], g['halfH']
    LX, LY = -0.62, -0.78
    show_glare = True

    for y in range(H):
        for x in range(W):
            d, nX, nY, nx, ny, px, py, dx, dy = _cavity(g, x, y)

            # ---- inside the glass cavity: transparent + inner shadow + pixel glare ----
            if d < 0:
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
                continue

            # ---- bezel zones (exactly as fullscreen.html) ----
            outer_edge = min(x, y, W - 1 - x, H - 1 - y)
            row_streak = (_hash(math.floor(x / 7), y) - 0.5) * 0.09
            fine_grain = (_hash(x, y) - 0.5) * 0.045
            grain = row_streak + fine_grain
            tone = 0.55

            if d < 1.35:
                # deep inner dark rubber gasket rim
                bounce = _clamp((nX * LX + nY * LY) * -0.5 + 0.5, 0.0, 1.0)
                tone = 0.02 + bounce * 0.07
            elif d < 2.2:
                # sharp dark recess catching faint bottom-right silver bounce
                bounce = _clamp(-(nX * LX + nY * LY), 0.0, 1.0)
                tone = 0.09 + bounce * 0.16
            elif d < 7.2:
                # 3D sloped inner silver chamfer facing inward toward the glass
                t = (d - 2.2) / 5.0
                slope_light = (-nX) * LX + (-nY) * LY
                tone = 0.44 + slope_light * 0.36 + t * 0.13 + grain * 0.7
                if 4.2 < d < 5.05 and slope_light > 0.25:
                    tone += 0.10
                if t < 0.2:
                    tone -= (0.2 - t) * 0.55
            elif d < 9.0:
                # crisp outer beveled silver lip / ridge around the screen
                ridge_light = nX * LX + nY * LY
                tone = 0.74 + ridge_light * 0.20 + grain * 0.4
                if ridge_light > 0.45 and d < 8.1:
                    tone = 0.96
                elif ridge_light < -0.55 and d >= 8.0:
                    tone -= 0.18
            elif d < 10.2:
                # engraved groove right outside the inner lip
                lit = nX * LX + nY * LY
                tone = 0.34 if lit < 0 else 0.46
            else:
                # pure brushed silver frame face
                gradX = 1.0 - x / float(W)
                gradY = 1.0 - y / float(H)
                sheen = gradX * 0.18 + gradY * 0.24
                band = math.sin((x * 0.012 + y * 0.022) * math.pi) * 0.06
                tone = 0.48 + sheen + band + grain
                if d < 11.4 and (nX * LX + nY * LY) >= -0.1:
                    tone += 0.14
                # outer molding groove hugging the edge of the viewport
                if outer_edge == 3:
                    tone -= 0.22
                elif outer_edge == 4:
                    tone += 0.10
                elif outer_edge == 1:
                    tone = 0.80 if (x < W / 2.0 or y < H / 2.0) else 0.32
                elif outer_edge == 0:
                    tone = 0.12
                # diagonal molded seam lines at the four corners
                corner_dist = abs(abs(px) - g['halfW'] - (abs(py) - g['halfH']))
                if dx > 1 and dy > 1 and corner_dist < 0.85 and outer_edge > 2:
                    tone -= 0.21
                elif dx > 1 and dy > 1 and 0.85 <= corner_dist < 1.8 and outer_edge > 2:
                    tone += 0.11
                # occasional faint vintage micro-scratches
                if _hash(math.floor(x / 3), y) > 0.9965 and outer_edge > 4:
                    tone += 0.12 if _hash(x, y * 3) > 0.5 else -0.12

            r, gg, b = PALETTE[_dither_index(tone, x, y)]
            c.px(x, y, (r, gg, b, 255))


def draw_tv_fullscreen_glass_bg(c: PixelCanvas):
    """Unlit convex sage-grey CRT glass (behind the bezel overlay when the TV is off)."""
    W, H = c.w, c.h
    g = _geom(W, H)
    sx0, sy0, halfW, halfH = g['sx0'], g['sy0'], g['halfW'], g['halfH']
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
            # gentle convex glass falloff (brighter upper-left, dark corners)
            d_c = math.sqrt((nx + 0.16) ** 2 * 0.40 + (ny + 0.20) ** 2 * 0.62)
            lum = 0.66 - d_c * 0.38
            # soft curved reflection crescent hugging the upper-left glass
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
