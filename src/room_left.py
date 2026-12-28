"""Left-side foreground layers: Tiffany Chandelier & Empty Tufted Wingback Armchair."""

import math
from palette import PixelCanvas, PAL, BAYER4, hash2, lerp_col, hex_rgb, rgba, add_pixel_outline


def draw_chandelier(c: PixelCanvas):
    """Rich Art Nouveau / Tiffany stained-glass chandelier in deep moss-green, olive & antique gold."""
    cx = 113

    # Vertical brass suspension rod & ceiling canopy collar
    c.rect(cx - 5, 0, cx + 6, 3, PAL['brass_d'])
    c.rect(cx - 4, 0, cx + 5, 2, PAL['brass_m'])
    c.rect(cx - 1, 2, cx + 2, 43, PAL['brass_d'])
    c.rect(cx, 2, cx + 1, 43, PAL['brass_l'])
    for cy in (12, 24, 36):
        c.fill_ellipse(cx, cy, 2.2, 1.4, PAL['brass_m'])
        c.px(cx, cy - 1, PAL['brass_hi'])

    # Deeper, moodier authentic Tiffany glass colors
    lead = hex_rgb('#17140b')
    g_dd = hex_rgb('#21200a')
    g_d  = hex_rgb('#3a3811')
    g_m  = hex_rgb('#5c581d')
    g_l  = hex_rgb('#80792b')
    g_hi = hex_rgb('#ab9b3c')
    am_m = hex_rgb('#a8802b')
    am_l = hex_rgb('#d4ae48')
    glow = hex_rgb('#f0d878')

    # Wider, flatter curved bell Tiffany shade (y: 44..69)
    top_y, bot_y = 44, 69
    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / float(bot_y - top_y)
        hw = 9.0 + 32.0 * (t ** 0.52)
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, hw)
            ang = math.asin(max(-1.0, min(1.0, nx)))
            seg = (ang + math.pi * 0.5) / (math.pi / 11.0)
            seg_id = int(seg)
            near_rib = abs(seg - round(seg)) < 0.095
            near_band = (y in (45, 51, 58, 65, 68, 69))

            if x == xl or x == xr or near_rib or near_band:
                col = lead
            else:
                tile_n = hash2(seg_id, y // 6, 1101)
                core = max(0.0, 1.0 - abs(nx) * 0.72) * (0.42 + 0.58 * t)
                if 59 <= y <= 65:
                    # Warm antique gold & olive floral frieze band
                    if (x + seg_id) % 5 == 0 and abs(nx) < 0.65:
                        col = glow
                    elif tile_n > 0.45:
                        col = am_l if abs(nx) < 0.75 else am_m
                    else:
                        col = g_l if abs(nx) < 0.75 else g_m
                elif y >= 66:
                    col = am_m if tile_n > 0.4 else g_m
                else:
                    if core > 0.66 and tile_n > 0.42:
                        col = g_hi
                    elif core > 0.48 or tile_n > 0.70:
                        col = g_l
                    elif core > 0.30 or tile_n > 0.34:
                        col = g_m
                    elif tile_n > 0.14:
                        col = g_d
                    else:
                        col = g_dd
            c.px(x, y, col)

    # Dark bronze scalloped lower rim & muted warm interior glow
    c.fill_ellipse(cx, 69, 40.5, 4.0, lead)
    c.fill_ellipse(cx, 69, 37.5, 2.8, am_l)
    c.fill_ellipse(cx, 68, 30.0, 1.8, glow)

    # Lush shadowed multi-tier beaded olive-gold fringe (y: 69..85)
    for x in range(cx - 40, cx + 41):
        nx = (x - cx) / 40.0
        start_y = 69 + int(round(3.5 * (1.0 - nx * nx)))
        swag = math.sin((x - cx) * 0.44) * 2.0
        length = int(round(10.0 + swag + (hash2(x, 71, 1105) - 0.5) * 3.0))
        for dy in range(length):
            yy = start_y + dy
            if x % 2 == 0:
                if dy == length - 1:
                    col = am_l if (x % 4 == 0 and abs(nx) < 0.75) else g_hi
                elif dy < 3:
                    col = g_dd if abs(nx) > 0.65 else g_d
                elif dy % 2 == 0:
                    col = g_l if abs(nx) < 0.68 else g_m
                else:
                    col = am_m if abs(nx) < 0.50 else g_d
                c.px(x, yy, col)
            elif dy < length - 2:
                c.px(x, yy, rgba(40, 38, 12, 185))

    # Top antique brass finial cap
    c.fill_ellipse(cx, 44, 7.0, 2.0, PAL['brass_d'])
    c.fill_ellipse(cx, 43, 5.2, 1.4, PAL['brass_l'])
    c.px(cx - 2, 42, PAL['brass_hi'])


def draw_armchair(c: PixelCanvas):
    """Empty deep antique oxblood/burgundy wingback armchair with draped plaid tartan blanket."""
    # Deep oxblood palette (darker than the gentleman's velvet suit so he pops warmly!)
    ch_dd = hex_rgb('#120406')
    ch_d  = hex_rgb('#24070c')
    ch_m  = hex_rgb('#3f0d16')
    ch_l  = hex_rgb('#5c1522')
    ch_ll = hex_rgb('#7d2130')
    ch_hi = hex_rgb('#a1343e')

    c.fill_ellipse(92, 249, 44.0, 6.0, rgba(12, 5, 4, 160))

    # 4 tapered mahogany legs
    legs = [
        (56, 232, 62, 248, PAL['mah_dd']),
        (80, 235, 86, 254, PAL['mah_d']),
        (127, 234, 134, 250, PAL['mah_d']),
        (114, 232, 119, 246, PAL['mah_dd']),
    ]
    for lx0, ly0, lx1, ly1, base in legs:
        c.fill_poly([(lx0, ly0), (lx1, ly0), (lx1 - 1, ly1), (lx0 + 1, ly1)], base)
        c.line(lx0 + 1, ly0, lx0 + 2, ly1, PAL['mah_m'])
        c.rect(lx0 + 1, ly1 - 1, lx1 - 1, ly1 + 1, PAL['ink'])

    # Main wingback silhouette backrest
    back_poly = [
        (46, 151), (53, 144), (66, 142), (96, 143), (112, 146),
        (121, 153), (124, 168), (122, 198), (117, 212), (55, 212),
        (47, 192), (43, 169)
    ]
    c.fill_poly(back_poly, ch_d)

    wing_l = [(42, 157), (48, 147), (58, 144), (64, 152), (61, 178), (50, 186), (43, 171)]
    c.fill_poly(wing_l, ch_m)
    wing_r = [(107, 148), (116, 147), (122, 155), (121, 177), (112, 188), (105, 174)]
    c.fill_poly(wing_r, ch_l)

    # Diamond-tufted inner backrest (visible when character is hidden!)
    for y in range(145, 200):
        for x in range(58, 111):
            if (x < 60 and y < 152) or (x > 108 and y < 154):
                continue
            tx = (x - 58) % 13
            ty = (y - 146) % 13
            d_cen = math.hypot(tx - 6.5, ty - 6.5)
            crease = abs(tx - 6.5) + abs(ty - 6.5)
            lum = 0.42 + (x - 58) * 0.0055 - (y - 146) * 0.003
            if d_cen < 1.5:
                col = ch_dd
            elif d_cen < 2.5:
                col = ch_d
            elif 7.5 < crease < 9.0:
                col = ch_d
            elif lum < 0.34:
                col = ch_d
            elif lum < 0.56:
                col = ch_m
            elif lum < 0.72:
                col = ch_l
            else:
                col = ch_ll
            c.px(x, y, col)

    # Rolled outer wing piping & warm firelight rim on right wing
    c.line(48, 147, 58, 144, ch_l)
    c.line(43, 157, 48, 147, ch_l)
    c.line(116, 147, 122, 155, ch_hi)
    c.line(122, 155, 121, 174, ch_ll)
    c.line(108, 148, 116, 147, ch_ll)

    # Draped plaid tartan throw blanket over left-center backrest (x: 60..92, y: 143..186)
    for y in range(143, 186):
        shift = int(round(math.sin((y - 143) * 0.09) * 1.8))
        x0, x1 = 60 + shift, 91 + shift
        if y == 185:
            for x in range(x0, x1, 2):
                c.px(x, y, PAL['pld_cr'])
                c.px(x, y + 1, PAL['pld_gy'])
            continue
        for x in range(x0, x1):
            bx = (x - x0) % 16
            by = (y - 143) % 15
            hx, hy = bx >= 8, by >= 7
            col = PAL['pld_dk'] if (hx and hy) else (PAL['pld_lb'] if hx else (PAL['pld_bl'] if hy else PAL['pld_cr']))
            if bx in (3, 4) or by in (3, 4):
                col = lerp_col(col, PAL['pld_rs'], 0.35)
            fold = math.sin((x - x0) * 0.38) * 0.14
            if fold < -0.07:
                col = lerp_col(col, PAL['ink'], 0.24)
            elif fold > 0.07:
                col = lerp_col(col, hex_rgb('#ebe4dd'), 0.12)
            if x == x0 or x == x1 - 1:
                col = lerp_col(col, PAL['ink'], 0.35)
            c.px(x, y, col)

    # Thick deep seat base & front apron skirt
    for y in range(210, 236):
        for x in range(55, 134):
            val = 0.25 + (x - 55) / 140.0 - (y - 210) / 55.0
            b = BAYER4[y & 3, x & 3]
            col = ch_m if val > 0.45 + b * 0.1 else (ch_d if val > 0.18 + b * 0.1 else ch_dd)
            c.px(x, y, col)

    # Brass nailhead studs along lower front trim
    for sx in range(60, 130, 6):
        c.px(sx, 232, PAL['brass_m'])

    # Plush rounded seat cushion
    for y in range(193, 214):
        for x in range(64, 125):
            nx = (x - 94.5) / 30.5
            ny = (y - 203.5) / 10.5
            if nx * nx * 0.88 + ny * ny * 0.92 > 1.08:
                continue
            lum = 0.32 + (ny * 0.42) + (nx * 0.15) - 0.16 * max(0.0, 1.0 - (nx * nx + ny * ny) * 2.0)
            b = BAYER4[y & 3, x & 3]
            col = ch_dd if lum < 0.18 + b * 0.08 else (ch_d if lum < 0.34 + b * 0.08 else (ch_m if lum < 0.52 + b * 0.08 else (ch_l if lum < 0.72 + b * 0.08 else ch_ll)))
            c.px(x, y, col)

    # Left rolled scroll armrest
    c.fill_poly([(49, 183), (65, 183), (70, 194), (70, 224), (51, 224), (47, 199)], ch_d)
    c.fill_ellipse(59, 190, 10.5, 8.5, ch_m)
    c.fill_ellipse(58, 189, 8.5, 6.5, ch_l)
    c.fill_ellipse(58, 188, 5.5, 3.8, ch_ll)
    c.fill_ellipse(59, 193, 6.0, 4.5, ch_d)
    c.line(53, 183, 65, 183, ch_hi)

    # Right rolled scroll armrest (warmly lit by fireplace!)
    c.fill_poly([(115, 186), (136, 186), (141, 197), (138, 226), (118, 226), (114, 199)], ch_m)
    c.fill_ellipse(127, 192, 11.5, 8.5, ch_l)
    c.fill_ellipse(127, 191, 9.0, 6.5, ch_ll)
    c.fill_ellipse(128, 189, 6.0, 3.5, ch_hi)
    c.fill_ellipse(129, 195, 5.8, 4.5, ch_m)
    c.fill_ellipse(129, 195, 3.5, 2.5, ch_d)
    for a_i in range(6):
        ang = math.radians(-160 + a_i * 55)
        c.px(round(129 + math.cos(ang) * 7.5), round(195 + math.sin(ang) * 6.5), PAL['brass_m'])

    add_pixel_outline(c, ch_dd, diagonal=False)
