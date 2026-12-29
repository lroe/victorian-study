"""Right-side assets: Vintage CRT TV, Walnut Credenza, Globe, Books, Floorboards, Persian Rug."""

import math
from palette import PixelCanvas, PAL, BAYER4, hash2, lerp_col, hex_rgb, rgba


def draw_floorboards(c: PixelCanvas):
    """Warm honey-oak floorboards running horizontally with gentle 1-point perspective."""
    row_ys = [220, 225, 231, 238, 246, 255, 265, 270]
    for r_i in range(len(row_ys) - 1):
        ry0, ry1 = row_ys[r_i], row_ys[r_i + 1]
        tone = (hash2(r_i, 1, 901) - 0.5) * 0.18
        for y in range(ry0, ry1):
            is_seam = (y == ry0)
            for x in range(0, 480):
                if is_seam:
                    c.px(x, y, PAL['oak_d'])
                    continue
                if y == ry0 + 1:
                    c.px(x, y, PAL['oak_l'])
                    continue
                joint_step = 74 + r_i * 18
                joint_off = (r_i * 37) % joint_step
                if (x + joint_off) % joint_step == 0:
                    c.px(x, y, PAL['oak_d'])
                    continue
                plank_id = (x + joint_off) // joint_step
                p_shift = (hash2(plank_id, r_i, 905) - 0.5) * 0.22
                grain = math.sin(x * 0.08 + y * 0.55 + plank_id * 1.7) * 0.5 + 0.5
                val = 0.44 + tone + p_shift + grain * 0.22 + hash2(x // 3, y, 909) * 0.08
                dist_f = abs(x - 191) / 86.0
                if dist_f < 1.0:
                    val += (1.0 - dist_f) ** 2 * 0.30
                b = BAYER4[y & 3, x & 3]
                if val < 0.26 + b * 0.07:
                    col = PAL['oak_dd']
                elif val < 0.44 + b * 0.07:
                    col = PAL['oak_d']
                elif val < 0.64 + b * 0.07:
                    col = PAL['oak_m']
                elif val < 0.80 + b * 0.07:
                    col = PAL['oak_l']
                elif val < 0.94 + b * 0.07:
                    col = PAL['oak_ll']
                else:
                    col = PAL['oak_hi']
                c.px(x, y, col)

    c.rect(0, 220, 480, 222, rgba(16, 8, 5, 110))


def draw_persian_rug(c: PixelCanvas):
    """Rich antique muted-crimson & pine-green Persian rug with diamond medallions & cream fringe."""
    y0, y1 = 237, 270
    cx = 247.0

    # Deeper vintage Persian palette (harmonizes cozily with oak floor & burgundy chair)
    r_dd = hex_rgb('#26090a')
    r_d  = hex_rgb('#471313')
    r_m  = hex_rgb('#6e201a')
    r_l  = hex_rgb('#8f3021')
    g_dd = hex_rgb('#1a2b1c')
    g_m  = hex_rgb('#2b452a')
    g_l  = hex_rgb('#45633a')
    au   = hex_rgb('#a17b39')
    cr   = hex_rgb('#c9b48d')
    fr_l = hex_rgb('#d4c2a1')
    fr_d = hex_rgb('#8c7a5c')

    for y in range(y0, y1):
        t = (y - y0) / float(y1 - y0)
        hw = 152.0 + t * 44.0
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))

        c.px(xl - 1, y, rgba(16, 8, 4, 105))
        c.px(xr + 1, y, rgba(16, 8, 4, 105))

        fringe_len = 5 + int(t * 2)
        for fi in range(1, fringe_len + 1):
            strand_on = ((y + int(fi * 0.2)) % 2 == 0)
            col_f = fr_l if (fi < fringe_len and strand_on) else fr_d
            if strand_on:
                c.px(xl - fi, y, col_f)
                c.px(xr + fi, y, col_f)
            elif fi <= 2:
                c.px(xl - fi, y, fr_d)
                c.px(xr + fi, y, fr_d)

        v = (t ** 0.88)
        for x in range(max(0, xl), min(480, xr + 1)):
            u = (x - xl) / max(1.0, (xr - xl))
            edge_u = min(u, 1.0 - u)
            edge_v = min(v, 1.0 - v)

            if edge_v < 0.06 or edge_u < 0.025:
                col = r_dd if ((x + y) % 3 == 0) else r_d
            elif edge_v < 0.17 or edge_u < 0.068:
                pat_x = int(u * 66)
                pat_y = int(v * 20)
                if (pat_x + pat_y) % 2 == 0 and ((pat_x % 4 == 1) or (pat_y % 3 == 1)):
                    col = cr if (pat_x % 4 == 2) else au
                elif (pat_x + pat_y) % 3 == 0:
                    col = g_l
                else:
                    col = g_m if (x % 2 == 0) else g_dd
            elif edge_v < 0.21 or edge_u < 0.082:
                col = cr if ((x + y) % 2 == 0) else au
            else:
                iu = (u - 0.082) / (1.0 - 0.164)
                iv = (v - 0.21) / (1.0 - 0.42)
                dy = abs(iv - 0.5) * 2.0
                d_med = min(abs(iu - 0.50) / 0.16, abs(iu - 0.18) / 0.13, abs(iu - 0.82) / 0.13)
                dist = d_med + dy * 1.12

                if dist < 0.20:
                    col = cr if (int(iu * 90) + int(iv * 28)) % 2 == 0 else au
                elif dist < 0.34:
                    col = g_dd if (x + y) % 2 == 0 else g_m
                elif dist < 0.50:
                    col = au if ((x ^ y) & 1) else r_l
                elif dist < 0.64:
                    col = cr if (abs(dist - 0.57) < 0.04) else r_dd
                elif dist < 0.80:
                    col = r_m if ((x + y) % 3 != 0) else r_l
                else:
                    sub_d = min(abs(iu - 0.34), abs(iu - 0.66)) * 7.8 + dy * 0.9
                    if sub_d < 0.35:
                        col = au if (x + y) % 2 == 0 else cr
                    elif sub_d < 0.58:
                        col = g_m
                    else:
                        n = hash2(x, y, 930)
                        col = r_d if n < 0.25 else (r_l if n > 0.82 else r_m)

            if x < 260 and y < 252:
                f = max(0.0, 1.0 - abs(x - 190) / 85.0) * (1.0 - (y - 237) / 20.0) * 0.22
                col = lerp_col(col, hex_rgb('#eb9e57'), f)
            c.px(x, y, col)


def draw_globe(c: PixelCanvas, cx, cy, r=10):
    """Crisp vintage tabletop globe with cerulean oceans, shaded continents & brass meridian."""
    base_y = cy + r + 3
    c.fill_ellipse(cx, base_y, 7.5, 2.0, PAL['brass_d'])
    c.fill_ellipse(cx, base_y - 1, 6.8, 1.7, PAL['brass_m'])
    c.rect(cx - 2, base_y - 4, cx + 3, base_y - 1, PAL['brass_l'])
    c.rect(cx - 1, base_y - 4, cx + 1, base_y - 1, PAL['brass_hi'])

    for ang_i in range(180):
        ang = math.radians(-115 + ang_i * 1.15)
        mx = cx + math.cos(ang) * (r + 1.8)
        my = cy + math.sin(ang) * (r + 1.8)
        c.px(round(mx), round(my), PAL['brass_l'] if math.sin(ang) < 0 else PAL['brass_d'])
        c.px(round(mx + 0.6), round(my), PAL['brass_hi'] if ang_i < 80 else PAL['brass_m'])

    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            nx = (x - cx) / float(r)
            ny = (y - cy) / float(r)
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1.0 - d2))
            lit = max(0.0, min(1.0, (-nx * 0.45 - ny * 0.50 + nz * 0.72) * 0.85 + 0.15))
            u = math.atan2(nx, nz) + 0.45
            v = ny * 0.92 + nx * 0.35
            cont = (
                math.sin(u * 2.4 + 0.5) * math.cos(v * 3.1 - 0.3) +
                0.55 * math.cos(u * 4.8 - v * 2.2) +
                0.28 * math.sin(v * 6.0 + u * 2.0)
            )
            if cont > 0.32:
                col = PAL['glb_ll'] if lit > 0.72 else (PAL['glb_lm'] if lit > 0.48 else (PAL['glb_ld'] if lit > 0.28 else lerp_col(PAL['glb_ld'], PAL['ink'], 0.35)))
                if 0.32 < cont < 0.42 and lit > 0.5:
                    col = PAL['glb_tan']
            else:
                col = PAL['glb_hi'] if lit > 0.82 else (PAL['glb_ol'] if lit > 0.58 else (PAL['glb_om'] if lit > 0.32 else PAL['glb_od']))
            if d2 > 0.87:
                col = lerp_col(col, PAL['ink'], 0.45)
            c.px(x, y, col)

    c.px(cx, cy - r - 2, PAL['brass_hi'])
    c.px(cx, cy - r - 1, PAL['brass_l'])


def draw_credenza(c: PixelCanvas):
    """Dark walnut vintage TV console/credenza widened to anchor presentation-size CRT TV (x: 244..477, y: 181..232)."""
    for fx in (251, 314, 408, 470):
        c.fill_ellipse(fx, 232, 5.5, 1.5, rgba(12, 6, 4, 150))
    c.rect(247, 224, 474, 228, rgba(14, 7, 5, 115))

    for fx in (249, 312, 406, 468):
        c.fill_poly([(fx - 1, 223), (fx + 5, 223), (fx + 4, 231), (fx, 231)], PAL['wal_d'])
        c.line(fx, 223, fx + 1, 231, PAL['wal_l'])
        c.rect(fx, 230, fx + 4, 231, PAL['wal_dd'])

    c.rect(248, 188, 473, 224, PAL['wal_d'])
    c.rect(248, 188, 473, 190, PAL['wal_dd'])
    c.rect(248, 221, 473, 224, PAL['wal_m'])
    c.rect(248, 223, 473, 224, PAL['wal_dd'])

    c.rect(244, 181, 477, 182, PAL['wal_hi'])
    c.rect(244, 182, 477, 184, PAL['wal_ll'])
    c.rect(244, 184, 477, 186, PAL['wal_m'])
    c.rect(244, 186, 477, 188, PAL['wal_dd'])

    def draw_door_pair(dx0, dx1):
        mid = (dx0 + dx1) // 2
        for px0, px1, is_left in ((dx0, mid - 1, True), (mid + 1, dx1, False)):
            c.rect(px0, 191, px1, 220, PAL['wal_m'])
            c.rect_outline(px0, 191, px1, 220, PAL['wal_dd'])
            c.rect(px0 + 1, 192, px1 - 1, 193, PAL['wal_l'])
            ix0, ix1 = px0 + 4, px1 - 4
            iy0, iy1 = 195, 216
            for y in range(iy0, iy1):
                for x in range(ix0, ix1):
                    nx = (x - (ix0 + ix1) * 0.5) / max(1.0, (ix1 - ix0) * 0.5)
                    arch_y = iy0 + int(3.0 * nx * nx)
                    if y < arch_y:
                        continue
                    if y == arch_y or x == ix0 or x == ix1 - 1 or y == iy1 - 1:
                        col = PAL['wal_dd']
                    elif y == arch_y + 1 or x == ix0 + 1:
                        col = PAL['wal_ll']
                    elif x == ix1 - 2 or y == iy1 - 2:
                        col = PAL['wal_d']
                    else:
                        col = PAL['wal_m']
                    c.px(x, y, col)
            kx = (px1 - 3) if is_left else (px0 + 2)
            c.rect(kx, 204, kx + 2, 207, PAL['brass_m'])
            c.px(kx, 204, PAL['brass_spec'])
            c.px(kx + 1, 207, PAL['brass_d'])

    draw_door_pair(253, 314)
    draw_door_pair(407, 468)

    c.rect(318, 191, 403, 221, PAL['shadow'])
    c.rect(318, 191, 403, 194, PAL['ink'])
    c.rect(319, 205, 369, 206, PAL['wal_l'])
    c.rect(319, 206, 369, 208, PAL['wal_d'])

    # Upper shelf horizontal book stack
    c.rect(325, 201, 349, 205, hex_rgb('#3c5944'))
    c.rect(325, 201, 349, 202, hex_rgb('#689171'))
    c.rect(326, 197, 347, 201, hex_rgb('#5c4738'))
    c.rect(326, 197, 347, 198, hex_rgb('#947b64'))
    c.rect(328, 195, 344, 197, hex_rgb('#a89779'))

    books = [
        (322, 209, 5, hex_rgb('#214563'), hex_rgb('#467ba3')),
        (327, 208, 4, hex_rgb('#1d3d2f'), hex_rgb('#3d755a')),
        (331, 210, 5, hex_rgb('#5e2320'), hex_rgb('#9c4138')),
        (336, 208, 4, hex_rgb('#2e475e'), hex_rgb('#587fa3')),
        (340, 211, 5, hex_rgb('#73331c'), hex_rgb('#b35935')),
        (345, 209, 4, hex_rgb('#3d2f4a'), hex_rgb('#6e5682')),
    ]
    for bx, by, bw, dk, lt in books:
        c.rect(bx, by, bx + bw, 221, dk)
        c.rect(bx + 1, by, bx + bw - 1, 221, lt)
        c.rect(bx + 1, by + 3, bx + bw - 1, by + 4, PAL['brass_l'])

    c.rect(352, 217, 369, 221, hex_rgb('#6e201d'))
    c.rect(352, 217, 369, 218, hex_rgb('#a63f38'))
    c.rect(353, 213, 368, 217, hex_rgb('#264c2d'))
    c.rect(353, 213, 368, 214, hex_rgb('#518757'))

    draw_globe(c, 385, 207, r=10)


def _draw_knurled_dial(c: PixelCanvas, cx, cy, r, angle_rad):
    """Crisp vintage VHF/UHF rotary television dial with tick ring & knurled pointer knob."""
    for i in range(12):
        a = i * math.pi / 6.0
        tx0 = cx + math.cos(a) * (r + 1.8)
        ty0 = cy + math.sin(a) * (r + 1.8)
        tx1 = cx + math.cos(a) * (r + 3.0)
        ty1 = cy + math.sin(a) * (r + 3.0)
        c.line(round(tx0), round(ty0), round(tx1), round(ty1), PAL['bz_dd'] if i % 3 == 0 else PAL['bz_d'])

    c.fill_ellipse(cx, cy, r + 1.1, r + 1.1, PAL['bz_dd'])
    c.fill_ellipse(cx, cy, r, r, PAL['bz_hi'])
    c.fill_ellipse(cx + 0.6, cy + 0.6, r - 0.6, r - 0.6, PAL['bz_d'])
    c.fill_ellipse(cx, cy, r - 1.6, r - 1.6, PAL['tv_wd'])
    px0 = cx - math.cos(angle_rad) * (r - 2.0)
    py0 = cy - math.sin(angle_rad) * (r - 2.0)
    px1 = cx + math.cos(angle_rad) * (r - 1.8)
    py1 = cy + math.sin(angle_rad) * (r - 1.8)
    c.line(round(px0), round(py0), round(px1), round(py1), PAL['bz_spec'])
    c.line(round(px0), round(py0 + 1), round(px1), round(py1 + 1), PAL['bz_d'])
    c.px(round(px1), round(py1), PAL['brass_spec'])
    c.px(cx, cy, PAL['bz_m'])


def draw_crt_tv(c: PixelCanvas, screen_on=False):
    """
    LARGE EXACT 16:9 PRESENTATION CRT TV (screen: 192x108 px -> exact 10x scale of 1920x1080!).
    Cabinet: x: 244..477, y: 31..175 | Screen: x: 252..444, y: 42..150 (192x108).
    """
    x0, y0, x1, y1 = 244, 31, 477, 175

    c.rect(x0 + 3, y0 + 5, x1 + 3, y1 + 3, rgba(12, 6, 4, 125))

    # Tapered angled walnut legs solidly resting on credenza (y: 175..182)
    c.fill_poly([(267, 175), (277, 175), (274, 182), (270, 182)], PAL['tv_wd'])
    c.line(268, 175, 271, 182, PAL['tv_wl'])
    c.fill_ellipse(272, 182, 5.5, 1.3, rgba(10, 5, 3, 160))
    c.fill_poly([(443, 175), (453, 175), (450, 182), (446, 182)], PAL['tv_wd'])
    c.line(444, 175, 447, 182, PAL['tv_wl'])
    c.fill_ellipse(448, 182, 5.5, 1.3, rgba(10, 5, 3, 160))

    # Outer walnut cabinet shell
    for y in range(y0, y1):
        for x in range(x0, x1):
            if y == y0 or x == x0:
                col = PAL['tv_whi']
            elif y == y0 + 1 or y == y0 + 2:
                col = PAL['tv_wl']
            elif y == y1 - 1 or x == x1 - 1:
                col = PAL['wal_dd']
            elif y >= y1 - 3 or x >= x1 - 3:
                col = PAL['tv_wd']
            else:
                g = math.sin(y * 0.22 + x * 0.025) * 0.5 + 0.5
                col = PAL['tv_wl'] if g > 0.74 else (PAL['tv_wd'] if g < 0.20 else PAL['tv_wm'])
            c.px(x, y, col)

    c.rect_outline(x0 + 3, y0 + 3, x1 - 3, y1 - 3, PAL['wal_dd'])
    c.rect_outline(x0 + 4, y0 + 4, x1 - 4, y1 - 4, PAL['tv_whi'])

    # Antique warm pewter-silver metallic bezel framing 16:9 screen (x: 248..448, y: 36..156)
    bz_dd = hex_rgb('#2e2d29')
    bz_d  = hex_rgb('#4d4b44')
    bz_m  = hex_rgb('#737065')
    bz_l  = hex_rgb('#9b9788')
    bz_hi = hex_rgb('#c2bda8')

    bx0, by0, bx1, by1 = 248, 36, 448, 156
    for y in range(by0, by1):
        for x in range(bx0, bx1):
            ny = (y - by0) / float(by1 - by0)
            nx = (x - bx0) / float(bx1 - bx0)
            if y <= by0 + 1 or x <= bx0 + 1:
                col = bz_hi
            elif y >= by1 - 2 or x >= bx1 - 2:
                col = bz_dd
            else:
                sheen = 0.58 - ny * 0.22 - nx * 0.14
                b = BAYER4[y & 3, x & 3]
                col = bz_l if sheen > 0.48 + b * 0.06 else (bz_m if sheen > 0.30 + b * 0.06 else bz_d)
            c.px(x, y, col)

    # Crisp thin recessed inner frame hugging exact 192x108 (16:9) screen!
    c.rect_outline(250, 40, 446, 152, bz_hi)
    c.rect(251, 41, 445, 151, hex_rgb('#21221e'))

    # EXACT 16:9 CRT glass screen (x: 252..444, y: 42..150 -> 192 x 108 px!)
    crt_ramp = [
        hex_rgb('#2e332f'),
        hex_rgb('#3f4540'),
        hex_rgb('#4f564f'),
        hex_rgb('#5f665d'),
        hex_rgb('#6e746a'),
        hex_rgb('#7d8378'),
        hex_rgb('#8e9488'),
        hex_rgb('#abb1a4'),
        hex_rgb('#cdd2c4'),
    ]
    sx0, sy0, sx1, sy1 = 252, 42, 444, 150
    sw, sh = sx1 - sx0, sy1 - sy0
    for ry in range(sh):
        for rx in range(sw):
            nx = (rx + 0.5) / (sw * 0.5) - 1.0
            ny = (ry + 0.5) / (sh * 0.5) - 1.0
            # Gentle retro rounded corners while preserving crisp full 16:9 usable display!
            pillow = (abs(nx) ** 9.5) + (abs(ny) ** 9.5)
            if pillow > 0.992:
                continue
            gx, gy = sx0 + rx, sy0 + ry

            d_cen = math.sqrt((nx + 0.14) ** 2 * 0.45 + (ny + 0.18) ** 2 * 0.72)
            lum = 0.72 - d_cen * 0.40
            if pillow > 0.72:
                lum -= (pillow - 0.72) * 0.90

            # Smooth sweeping curved studio-window specular sheen in upper-left quadrant
            if nx < -0.10 and ny < 0.20:
                curve_d = math.hypot((nx + 0.10) * 1.02, (ny + 0.04) * 1.08)
                if 0.70 < curve_d < 0.90:
                    band = 1.0 - abs(curve_d - 0.80) / 0.10
                    diag = (-0.56 - (nx + ny))
                    ang_fade = max(0.0, min(1.0, diag / 0.40))
                    top_fade = max(0.0, min(1.0, (-0.16 - nx) / 0.34))
                    left_fade = max(0.0, min(1.0, (0.16 - ny) / 0.26))
                    lum += (band ** 1.45) * ang_fade * top_fade * left_fade * 0.42

            if gy % 2 == 0:
                lum -= 0.020

            pos = max(0.0, min(1.0, lum)) * (len(crt_ramp) - 1)
            idx = min(len(crt_ramp) - 2, int(pos))
            frac = pos - idx
            b = BAYER4[gy & 3, gx & 3]
            col = crt_ramp[idx + 1] if frac > b else crt_ramp[idx]
            c.px(gx, gy, col)

    # Lower horizontal mid-century walnut valance & acoustic vent bar (x: 248..448, y: 158..171)
    c.rect(248, 158, 448, 171, PAL['tv_wd'])
    c.rect_outline(248, 158, 448, 171, PAL['ink'])
    for gy in range(160, 169, 2):
        c.rect(252, gy, 444, gy + 1, PAL['ink'])
        c.rect(252, gy + 1, 444, gy + 2, PAL['tv_wm'])
    # Tiny centered brass nameplate plaque
    c.rect(334, 161, 362, 168, PAL['brass_d'])
    c.rect(335, 162, 361, 167, PAL['brass_l'])
    c.rect(336, 163, 360, 165, PAL['brass_hi'])

    # Slim sleek vertical walnut control strip on far right (x: 450..473, y: 36..171)
    px0, py0, px1, py1 = 450, 36, 473, 171
    c.rect(px0, py0, px1, py1, PAL['tv_wd'])
    c.rect_outline(px0, py0, px1, py1, PAL['wal_dd'])

    # Upper perforated acoustic speaker grille (speaker above, y: 38..92)
    c.rect(px0 + 2, 38, px1 - 2, 92, PAL['tv_wd'])
    c.rect_outline(px0 + 2, 38, px1 - 2, 92, PAL['ink'])
    for gy in range(41, 90, 2):
        for gx in range(453, 470, 2):
            c.px(gx, gy, PAL['ink'])
            c.px(gx + 1, gy, PAL['tv_wl'] if (gx + gy) % 4 == 0 else PAL['tv_wm'])
            c.px(gx, gy + 1, PAL['tv_wd'])

    # Lower brushed pewter dial plate with knurled knobs & push buttons (y: 96..163)
    c.ramp_rect(px0 + 2, 96, px1 - 2, 163, [bz_l, bz_m, bz_d], vertical=False)
    c.rect_outline(px0 + 2, 96, px1 - 2, 163, bz_dd)
    c.rect(px0 + 3, 97, px1 - 3, 98, bz_hi)
    for sx_s, sy_s in ((px0 + 3, 99), (px1 - 4, 99), (px0 + 3, 160), (px1 - 4, 160)):
        c.px(sx_s, sy_s, bz_dd)

    _draw_knurled_dial(c, 461, 113, 5.2, -0.7)
    _draw_knurled_dial(c, 461, 134, 5.0, 0.9)

    for kx in (456, 466):
        c.fill_ellipse(kx, 151, 2.5, 2.5, bz_dd)
        c.fill_ellipse(kx, 151, 1.9, 1.9, bz_hi)
        c.px(kx, 150, PAL['bz_spec'])

    # Tiny antique brass power badge
    c.rect(457, 165, 465, 168, PAL['brass_m'])
    c.rect(458, 166, 464, 167, PAL['brass_spec'])
