"""Illustrated fullscreen vintage CRT frame (480x270) with a lush sculpted silver bezel.

Screen cutout is an exact 384x216 (16:9) rounded CRT viewport at (48, 27) -> 2x pixel-exact
scaling of the 192x108 live TV buffer. The bezel is a detailed, hand-illustrated antique
brushed-silver frame: beveled molding, satin sheen, engraved trim, corner screws, fluted
left column, rotary channel/volume knobs, stamped speaker louvers, brass VICTORIA plaque
and a recessed power LED socket.
"""

import math
from palette import PixelCanvas, PAL, BAYER4, hex_rgb, rgba, hash2

# Exact 16:9 inner presentation viewport: 384 x 216 (centered on 480 x 270, 2x of 192x108)
TV_FS_SCREEN = {'x': 48, 'y': 27, 'width': 384, 'height': 216, 'aspect_ratio': '16:9'}
TV_FS_LED = {'x': 404, 'y': 253}
TV_FS_GLASS_RADIUS = 14

# Silver ramp (cool antique pewter-silver with warm room bounce)
SIL = [
    hex_rgb('#1b1d1b'),  # 0 darkest seam
    hex_rgb('#33362f'),  # 1 dark
    hex_rgb('#50534c'),  # 2
    hex_rgb('#6f736b'),  # 3
    hex_rgb('#8f938a'),  # 4
    hex_rgb('#aeb2a8'),  # 5
    hex_rgb('#c9ccc2'),  # 6
    hex_rgb('#e2e4da'),  # 7 bright specular
    hex_rgb('#f6f7ef'),  # 8 hot specular
]

# 4x5 engraved pixel font for the brand plaque
FONT45 = {
    'V': ['10001', '10001', '10001', '01010', '00100'],
    'I': ['111', '010', '010', '010', '111'],
    'C': ['01110', '10001', '10000', '10001', '01110'],
    'T': ['11111', '00100', '00100', '00100', '00100'],
    'O': ['01110', '10001', '10001', '10001', '01110'],
    'R': ['11110', '10001', '11110', '10100', '10011'],
    'A': ['01110', '10001', '11111', '10001', '10001'],
}

# geometry
SX0, SY0, SW, SH = 48, 27, 384, 216
SX1, SY1 = SX0 + SW, SY0 + SH
RAD = TV_FS_GLASS_RADIUS


def _sdf_round_rect(px, py, x0, y0, x1, y1, r):
    """Signed distance (negative inside) + outward gradient for a rounded rectangle."""
    cx = min(max(px, x0 + r), x1 - r)
    cy = min(max(py, y0 + r), y1 - r)
    dx, dy = px - cx, py - cy
    d = math.hypot(dx, dy)
    if d > 1e-6:
        return d - r, dx / d, dy / d
    # inside core: gradient points to nearest edge
    dl = px - x0
    dr = x1 - px
    dt = py - y0
    db = y1 - py
    m = min(dl, dr, dt, db)
    if m == dl:
        return -dl, -1.0, 0.0
    if m == dr:
        return -dr, 1.0, 0.0
    if m == dt:
        return -dt, 0.0, -1.0
    return -db, 0.0, 1.0


def _sil_tone(v, x, y, dither=0.035):
    """Quantize a 0..1 silver illumination value into the 9-step ramp with light ordered dither."""
    b = BAYER4[y & 3, x & 3] - 0.5
    pos = max(0.0, min(0.999, v + b * dither)) * (len(SIL) - 1)
    return SIL[int(pos)]


def _satin(px, py):
    """Brushed antique-silver face illumination (0..1) — soft diagonal sheen + fine brushing."""
    nx = (px - 6) / 468.0
    ny = (py - 6) / 258.0
    # broad top-left key light falling off to darker bottom-right
    v = 0.74 - 0.22 * nx - 0.20 * ny
    # diagonal specular sweep bands across the satin face
    diag = px * 0.42 + py
    v += 0.16 * math.exp(-((diag - 150.0) / 46.0) ** 2)
    v += 0.10 * math.exp(-((diag - 330.0) / 70.0) ** 2)
    # faint horizontal brushed-metal hairlines (long clusters, deterministic)
    row_n = hash2(py, 7, 911) - 0.5
    v += row_n * 0.055
    seg = hash2(py, px // 14, 577) - 0.5
    v += seg * 0.05
    return v


def _in_round_rect(px, py, x0, y0, x1, y1, r):
    cx = min(max(px + 0.5, x0 + r), x1 - r)
    cy = min(max(py + 0.5, y0 + r), y1 - r)
    return (px + 0.5 - cx) ** 2 + (py + 0.5 - cy) ** 2 <= r * r


def draw_tv_fullscreen_frame(c: PixelCanvas):
    """Illustrated antique walnut + brushed-silver CRT frame with transparent 384x216 screen."""
    W, H = c.w, c.h
    # =====================================================================
    # 1. Outer walnut cabinet border (0..5 px) with beveled mitered corners
    # =====================================================================
    for y in range(H):
        for x in range(W):
            dx = min(x, W - 1 - x)
            dy = min(y, H - 1 - y)
            e = min(dx, dy)
            if e > 5:
                continue
            if e == 0:
                col = hex_rgb('#150a07')
            elif e == 5:
                col = hex_rgb('#0d0605')
            elif (dx <= dy and x < W // 2) or (dy < dx and y < H // 2):
                # top / left lit wood facets
                col = hex_rgb('#8a5632') if e == 1 else (hex_rgb('#6c4226') if e == 2 else hex_rgb('#4f2f1a'))
            else:
                # bottom / right shaded facets
                col = hex_rgb('#3a2113') if e == 1 else (hex_rgb('#2d190e') if e == 2 else hex_rgb('#22120a'))
            # wood grain streaks
            if 1 < e < 5:
                g = hash2(x // 9 if dy < dx else x, y // 9 if dx <= dy else y, 313)
                if g > 0.80:
                    col = hex_rgb('#5d3820') if e < 4 else col
                elif g < 0.16:
                    col = hex_rgb('#2a160c')
            # 45-degree miter seam at the corners
            if e <= 5 and abs(dx - dy) == 0 and min(dx, dy) >= 0:
                col = hex_rgb('#1c0f09')
            c.px(x, y, col)

    # =====================================================================
    # 2. Brushed antique-silver bezel body
    # =====================================================================
    # inner trim rectangle (engraved line around the recessed CRT surround area)
    TRX0, TRY0, TRX1, TRY1 = 32, 16, W - 32, H - 16   # just outside the recessed well
    WELL_X0, WELL_Y0, WELL_X1, WELL_Y1 = 38, 20, W - 38, H - 20   # recessed CRT surround
    WELL_R = 18

    for y in range(6, H - 6):
        for x in range(6, W - 6):
            # --- rounded CRT glass cutout & SDF ---
            sd, gx, gy = _sdf_round_rect(x + 0.5, y + 0.5, SX0, SY0, SX1, SY1, RAD)
            if sd < 0.0:
                # inside the glass: transparent, but bake a soft edge vignette (alpha dark)
                depth = -sd
                if depth < 11.0:
                    a = int(min(150, ((11.0 - depth) / 11.0) ** 1.8 * 150))
                    c.px(x, y, rgba(10, 13, 11, a))
                continue

            # distance from the outer bezel edge
            d_out = min(x - 6, W - 7 - x, y - 6, H - 7 - y)
            on_top = (y - 6) < (x - 6) and (y - 6) <= (H - 7 - y) or (y - 6) <= min(x - 6, W - 7 - x, H - 7 - y)
            on_left = (x - 6) <= min(y - 6, H - 7 - y, W - 7 - x)

            col = None
            # ---- 2a. outer molding steps (0..5 px inside the silver area) ----
            if d_out == 0:
                col = SIL[1]
            elif d_out == 1:
                col = SIL[7] if (on_top or on_left) else SIL[0]
            elif d_out == 2:
                col = SIL[6] if (on_top or on_left) else SIL[2]
            elif d_out == 3:
                col = SIL[5] if (on_top or on_left) else SIL[3]
            elif d_out == 4:
                col = SIL[2]
            elif d_out == 5:
                col = SIL[6] if (on_top or on_left) else SIL[1]

            # ---- 2b. engraved inner trim line (rounded rect ring) ----
            if col is None:
                sd_tr, tx, ty = _sdf_round_rect(x + 0.5, y + 0.5, TRX0, TRY0, TRX1, TRY1, 12)
                if abs(sd_tr) < 0.75:
                    # engraved groove: dark line with a bright lip on the lower/right side
                    col = SIL[1] if (ty <= 0 or tx <= 0) else SIL[7]

            # ---- 2c. recessed CRT surround well ----
            if col is None:
                sd_w, wx, wy = _sdf_round_rect(x + 0.5, y + 0.5, WELL_X0, WELL_Y0, WELL_X1, WELL_Y1, WELL_R)
                if sd_w < 0:
                    # inside the well but outside the glass: sloped silver wall + gasket
                    if sd > 3.4:
                        # sloped wall shading: light from top-left, hole walls facing down/right catch it
                        wall = 0.5 * gx + 0.82 * gy          # +1 = bottom wall (bright)
                        slope = (sd - 3.4) / 8.5             # 0 near gasket -> 1 at well rim
                        base = _satin(x, y)
                        v = base + (0.24 * wall) * (1.0 - 0.45 * slope) - 0.10 * (1.0 - slope) * (1 if wall < 0 else 0)
                        if wall > 0.55 and slope < 0.22:
                            v += 0.14                          # bright lip reflecting firelight
                        if wall < -0.45:
                            v -= 0.16                          # deep shadow overhang at top/left
                        # crisp rim line where the slope meets the well wall
                        if sd_w > -1.6:
                            v -= 0.28 if wall < 0.2 else 0.10
                        col = _sil_tone(v, x, y, dither=0.05)
                    elif sd > 1.8:
                        col = SIL[2] if (gx * 0.5 + gy * 0.8) > 0 else SIL[0]
                    else:
                        col = SIL[0] if sd > 0.7 else hex_rgb('#101211')

            # ---- 2d. main satin face ----
            if col is None:
                col = _sil_tone(_satin(x, y), x, y)

            c.px(x, y, col)

    # =====================================================================
    # 3. Corner slotted screws on the satin face
    # =====================================================================
    def screw(cx, cy, slot_angle=0.6):
        for oy in range(-4, 5):
            for ox in range(-4, 5):
                d = math.hypot(ox, oy)
                if d <= 3.9:
                    # shadow offset bottom-right
                    if d > 2.7:
                        col = SIL[0] if (ox + oy) > 0 else SIL[7]
                    elif d > 1.7:
                        col = SIL[5] if (ox + oy) < -1 else (SIL[3] if (ox + oy) < 1 else SIL[2])
                    else:
                        col = SIL[6] if (ox + oy) < 0 else SIL[4]
                    # machined slot
                    sa = min(abs(oy - math.tan(slot_angle) * ox), abs(ox - math.tan(slot_angle + 1.57) * oy))
                    if d < 2.9 and abs(oy * math.cos(slot_angle) - ox * math.sin(slot_angle)) < 0.62:
                        col = SIL[0]
                    c.px(cx + ox, cy + oy, col)
        c.px(cx - 7, cy + 5, SIL[0]); c.px(cx - 6, cy + 5, SIL[1])

    screw(18, 14, 0.7)
    screw(W - 19, 14, -0.6)
    screw(18, H - 15, -0.5)
    screw(W - 19, H - 15, 0.8)

    # =====================================================================
    # 4. Left column — three fluted decorative grooves + engraved cartouche
    # =====================================================================
    for fx in (20, 27, 34):
        for y in range(42, 236):
            # rounded flute ends
            if y < 46 or y > 231:
                rad = 2 if (y in (42, 43, 234, 235)) else 3
                for k in range(-rad, rad + 1):
                    col = SIL[1] if k < 0 else (SIL[7] if k == rad else SIL[5])
                    c.px(fx + k, y, col)
                continue
            c.px(fx - 3, y, SIL[3])   # soft left shade
            c.px(fx - 2, y, SIL[2])
            c.px(fx - 1, y, SIL[1])   # groove shadow
            c.px(fx, y, SIL[0])       # deep groove line
            c.px(fx + 1, y, SIL[6])   # lit right lip of groove
            c.px(fx + 2, y, SIL[7])
            c.px(fx + 3, y, SIL[4])
    # small engraved emblem at top of left column + brass tick at bottom
    c.fill_ellipse(27, 31, 3.6, 3.6, SIL[1])
    c.fill_ellipse(27, 31, 2.6, 2.6, SIL[6])
    c.fill_ellipse(27, 30.2, 1.6, 1.4, SIL[8])
    c.px(27, 31, SIL[2]); c.px(28, 31, SIL[2])
    for yy in range(243, 252):
        c.px(27, yy, SIL[2] if yy < 250 else SIL[1]); c.px(28, yy, SIL[7] if yy < 250 else SIL[4])

    # =====================================================================
    # 5. Right column — rotary channel & volume knobs + speaker louver grille
    # =====================================================================
    KX = 453

    def knob(cx, cy, r_out, pointer_deg, ticks=True):
        """Chrome-ringed rotary dial with dark fluted grip, pointer, specular arc & shadow."""
        if ticks:
            for i in range(9):
                ang = math.radians(-200 + i * 27.5)
                tx = int(round(cx + math.cos(ang) * (r_out + 3.2)))
                ty = int(round(cy + math.sin(ang) * (r_out + 3.2)))
                c.px(tx, ty, SIL[1])
                c.px(tx + 1, ty, SIL[6])
        # drop shadow bottom-right
        c.fill_ellipse(cx + 1.6, cy + 1.8, r_out + 0.6, r_out + 0.6, rgba(12, 13, 11, 130))
        # outer chrome bevel ring
        for oy in range(-int(r_out) - 3, int(r_out) + 4):
            for ox in range(-int(r_out) - 3, int(r_out) + 4):
                d = math.hypot(ox, oy)
                if d <= r_out + 1.4:
                    if d > r_out - 0.6:
                        # ring bevel lit top-left, dark bottom-right
                        v = 0.5 - (ox + oy) / (r_out * 2.6)
                        col = SIL[max(1, min(8, int(v * 8)))]
                    elif d > r_out * 0.62:
                        # knurled grip ridges radiating around the dial
                        ang = math.atan2(oy, ox)
                        ridge = 0.5 + 0.5 * math.sin(ang * 14)
                        col = SIL[2] if ridge > 0.35 else SIL[1]
                        if ridge > 0.78 and (ox + oy) < 0:
                            col = SIL[3]
                    else:
                        # brushed center cap
                        v = 0.56 - (ox + oy) * 0.05 + (0.18 if math.hypot(ox + r_out * 0.3, oy + r_out * 0.3) < r_out * 0.45 else 0)
                        col = _sil_tone(v, cx + ox, cy + oy, 0.02)
                    c.px(cx + ox, cy + oy, col)
        # pointer line from hub to rim
        for rr in range(1, int(r_out)):
            px = int(round(cx + math.cos(math.radians(pointer_deg)) * rr))
            py = int(round(cy + math.sin(math.radians(pointer_deg)) * rr))
            c.px(px, py, SIL[8] if rr > 2 else SIL[1])
            c.px(px, py + 1, rgba(10, 11, 10, 160))
        # center hub cap
        c.fill_ellipse(cx, cy, 1.6, 1.6, SIL[1])
        c.fill_ellipse(cx - 0.3, cy - 0.3, 0.9, 0.9, SIL[7])

    knob(KX, 62, 10.5, -52)
    knob(KX, 99, 7.6, 28, ticks=False)

    # small engraved labels under knobs (tiny 1px lettering dashes)
    for dy, wdt in ((80, 18), (117, 12)):
        for dx in range(-wdt // 2, wdt // 2):
            if (dx + 20) % 3 != 0:
                c.px(KX + dx, dy, SIL[1])

    # ---- stamped speaker louver grille (x 441..466, y 128..236) ----
    GX0, GX1, GY0, GY1 = 441, 466, 128, 236
    for y in range(GY0, GY1):
        for x in range(GX0, GX1):
            # rounded recessed frame
            edge_l = x - GX0
            edge_r = GX1 - 1 - x
            edge_t = y - GY0
            edge_b = GY1 - 1 - y
            if min(edge_l, edge_r, edge_t, edge_b) == 0:
                col = SIL[1]
            elif edge_l == 1 or edge_t == 1:
                col = SIL[2]
            elif edge_r == 1 or edge_b == 1:
                col = SIL[7]
            else:
                # louver slots: 3px dark slot then 4px rib
                phase = (y - GY0 - 3) % 8
                if 0 <= phase < 3:
                    col = SIL[0] if phase == 0 else (hex_rgb('#111311') if phase == 1 else SIL[1])
                    # inner left shading of each slot
                    if x < GX0 + 4:
                        col = SIL[1]
                elif phase == 3:
                    col = SIL[6]   # bright rib top edge
                elif phase == 4:
                    col = SIL[4]
                else:
                    col = SIL[3] if phase == 5 else (SIL[4] if phase == 6 else SIL[3])
                # soft vertical gradient across the grille
                if x >= GX1 - 3:
                    col = SIL[1] if phase < 3 else SIL[2]
            c.px(x, y, col)

    # =====================================================================
    # 6. Bottom panel — brass VICTORIA plaque, engraving dashes, power LED socket
    # =====================================================================
    PX0, PX1, PY0, PY1 = 199, 281, 247, 260
    c.rect(PX0 - 1, PY0 - 1, PX1 + 1, PY1 + 1, SIL[0])
    c.rect(PX0 - 2, PY0 - 2, PX1 + 2, PY1 + 2, SIL[2])
    c.rect(PX0 - 2, PY0 - 2, PX1 + 2, PY0 - 1, SIL[1])
    c.rect(PX0, PY0, PX1, PY1, PAL['brass_d'])
    c.rect(PX0 + 1, PY0 + 1, PX1 - 1, PY1 - 1, PAL['brass_m'])
    c.rect(PX0 + 1, PY0 + 1, PX1 - 1, PY0 + 2, PAL['brass_hi'])
    c.rect(PX0 + 1, PY0 + 1, PX0 + 2, PY1 - 1, PAL['brass_l'])
    c.rect(PX0 + 1, PY1 - 2, PX1 - 1, PY1 - 1, PAL['brass_d'])
    c.rect(PX1 - 2, PY0 + 1, PX1 - 1, PY1 - 1, PAL['brass_d'])
    c.rect(PX0 + 3, PY0 + 3, PX1 - 3, PY0 + 4, PAL['brass_l'])
    # engraved letters
    brand = 'VICTORIA'
    widths = [len(FONT45[ch][0]) for ch in brand]
    total = sum(widths) + (len(brand) - 1)
    x = (PX0 + PX1) // 2 - total // 2
    ty = PY0 + 4
    for ch in brand:
        rows = FONT45[ch]
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == '1':
                    c.px(x + rx + 1, ty + ry + 1, PAL['brass_spec'] if ry == 0 else PAL['brass_spec'])
                    c.px(x + rx, ty + ry, PAL['ink'])
                elif (rx + ry) % 2 == 0 and ry in (0, 4):
                    c.px(x + rx, ty + ry, PAL['brass_d'])
        x += len(rows[0]) + 1
    # tiny brass rivets on the plaque sides
    c.px(PX0 + 3, PY0 + 5, PAL['brass_d']); c.px(PX0 + 3, PY0 + 6, PAL['brass_hi'])
    c.px(PX1 - 4, PY0 + 5, PAL['brass_d']); c.px(PX1 - 4, PY0 + 6, PAL['brass_hi'])

    # engraved lettering dashes left & right of the plaque
    for x in range(56, 188):
        if (x // 2) % 3 != 2:
            c.px(x, 254, SIL[1])
            c.px(x, 255, SIL[6])
    for x in range(294, 384):
        if (x // 2) % 3 != 2:
            c.px(x, 254, SIL[1])
            c.px(x, 255, SIL[6])

    # power LED socket (bezel) + tiny engraved power symbol
    lx, ly = TV_FS_LED['x'], TV_FS_LED['y']
    c.fill_ellipse(lx + 0.6, ly + 0.8, 4.4, 4.4, SIL[1])
    c.fill_ellipse(lx, ly, 4.0, 4.0, SIL[0])
    c.fill_ellipse(lx, ly, 2.9, 2.9, SIL[4])
    c.fill_ellipse(lx, ly, 2.2, 2.2, hex_rgb('#57160f'))
    c.fill_ellipse(lx - 0.6, ly - 0.6, 1.0, 1.0, hex_rgb('#8a2a1c'))
    # engraved power icon to the right of LED
    ix, iy = lx + 14, ly
    for ang_i in (40, 80, 120, 160, 200, 240, 280, 320):
        aa = math.radians(ang_i)
        c.px(round(ix + math.cos(aa) * 3.0), round(iy + math.sin(aa) * 3.0), SIL[1])
        c.px(round(ix + math.cos(aa) * 3.0) + 1, round(iy + math.sin(aa) * 3.0) + 1, SIL[6])
    c.px(ix, iy - 3, SIL[1]); c.px(ix, iy - 2, SIL[1])
    c.px(ix + 1, iy - 3, SIL[6]); c.px(ix + 1, iy - 2, SIL[6])


def draw_tv_fullscreen_glass_bg(c: PixelCanvas):
    """Default unlit convex sage-grey CRT glass with reflection sweep (behind the bezel overlay)."""
    # Paint the whole canvas dark so there are no stray transparent edges
    for y in range(c.h):
        for x in range(c.w):
            c.px(x, y, hex_rgb('#121514'))
    crt = [
        hex_rgb('#262b27'), hex_rgb('#333934'), hex_rgb('#434a43'),
        hex_rgb('#535b52'), hex_rgb('#646c61'), hex_rgb('#757d71'),
        hex_rgb('#8b9386'), hex_rgb('#aeb5a7'), hex_rgb('#ccd2c3'),
    ]
    for ry in range(SH):
        for rx in range(SW):
            nx = (rx + 0.5) / (SW * 0.5) - 1.0
            ny = (ry + 0.5) / (SH * 0.5) - 1.0
            # gentle convex glass falloff (brighter upper-left, dark corners)
            d_c = math.sqrt((nx + 0.16) ** 2 * 0.40 + (ny + 0.20) ** 2 * 0.62)
            lum = 0.66 - d_c * 0.38
            # soft curved reflection crescent hugging the upper-left glass
            if nx < 0.05 and ny < 0.35:
                cd = math.hypot((nx + 0.16) * 0.98, (ny + 0.06) * 1.08)
                ring = math.exp(-((cd - 0.70) / 0.055) ** 2)
                fade = max(0.0, min(1.0, (-0.10 - (nx + ny * 0.7)) / 0.55))
                lum += ring * fade * 0.34
            # secondary short glint near lower-left
            if ny > 0.45 and nx < -0.35:
                g2 = max(0.0, 1.0 - abs((nx + 0.64) * 0.8 + (ny - 0.74)) / 0.09)
                lum += g2 * 0.10
            # subtle horizontal raster scan modulation
            if ry % 2 == 0:
                lum -= 0.022
            b = BAYER4[(SY0 + ry) & 3, (SX0 + rx) & 3]
            pos = max(0.0, min(0.999, lum + (b - 0.5) * 0.055)) * (len(crt) - 1)
            c.px(SX0 + rx, SY0 + ry, crt[int(pos)])


def render_preview(outdir='/tmp/opencode/cam'):
    """Dev helper: render frame over checker + glass for quick inspection."""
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
