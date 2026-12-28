"""Left-side foreground layers: Tiffany Chandelier & Plush Tufted Wingback Armchair."""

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

    lead = hex_rgb('#17140b')
    g_dd = hex_rgb('#21200a')
    g_d  = hex_rgb('#3a3811')
    g_m  = hex_rgb('#5c581d')
    g_l  = hex_rgb('#80792b')
    g_hi = hex_rgb('#ab9b3c')
    am_m = hex_rgb('#a8802b')
    am_l = hex_rgb('#d4ae48')
    glow = hex_rgb('#f0d878')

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

    c.fill_ellipse(cx, 69, 40.5, 4.0, lead)
    c.fill_ellipse(cx, 69, 37.5, 2.8, am_l)
    c.fill_ellipse(cx, 68, 30.0, 1.8, glow)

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

    c.fill_ellipse(cx, 44, 7.0, 2.0, PAL['brass_d'])
    c.fill_ellipse(cx, 43, 5.2, 1.4, PAL['brass_l'])
    c.px(cx - 2, 42, PAL['brass_hi'])


def _draw_scroll_arm(c: PixelCanvas, cx_roll, top_y, bot_y, rx_roll, is_right, ch_dd, ch_d, ch_m, ch_l, ch_ll, ch_hi):
    """Draw a plush, symmetrical rolled Victorian scroll armrest with carved piping & brass studs."""
    side = 1 if is_right else -1
    # Side panel connecting roll seamlessly down into lower base frame (zero floating gap!)
    x0 = cx_roll - rx_roll
    x1 = cx_roll + rx_roll
    for y in range(top_y + 2, bot_y + 1):
        t = (y - (top_y + 2)) / max(1.0, (bot_y - top_y - 2))
        bulge = 1.0 * math.sin(t * math.pi)
        xl = int(round(x0 - (bulge if not is_right else 0)))
        xr = int(round(x1 + (bulge if is_right else 0)))
        for x in range(xl, xr + 1):
            nx = (x - cx_roll) / max(1.0, rx_roll)
            # Firelight warms the right face and outer curve gently
            lum = 0.28 + (0.28 if is_right else -0.05) + nx * (0.22 if is_right else 0.14) - t * 0.28
            b = BAYER4[y & 3, x & 3]
            if lum < 0.14 + b * 0.06: col = ch_dd
            elif lum < 0.30 + b * 0.06: col = ch_d
            elif lum < 0.50 + b * 0.06: col = ch_m
            elif lum < 0.70 + b * 0.06: col = ch_l
            else: col = ch_ll
            c.px(x, y, col)

    # Rounded top barrel curve of the rolled arm
    for y in range(top_y - 7, top_y + 8):
        for x in range(cx_roll - rx_roll - 1, cx_roll + rx_roll + 2):
            nx = (x - cx_roll) / (rx_roll + 1.0)
            ny = (y - top_y) / 7.5
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            lum = 0.52 - ny * 0.34 + (0.18 if is_right else 0.0) + nx * (0.16 if is_right else 0.08)
            b = BAYER4[y & 3, x & 3]
            if d2 > 0.88: col = ch_dd
            elif lum < 0.25 + b * 0.06: col = ch_d
            elif lum < 0.46 + b * 0.06: col = ch_m
            elif lum < 0.68 + b * 0.06: col = ch_l
            elif lum < 0.86 + b * 0.06: col = ch_ll
            else: col = ch_hi
            c.px(x, y, col)

    # Recessed front scrolled rosette face (crisp matching spiral pleat & brass nailheads!)
    fy = top_y + 3
    for y in range(fy - 5, fy + 6):
        for x in range(cx_roll - 7, cx_roll + 8):
            nx = (x - cx_roll) / 6.8
            ny = (y - fy) / 5.0
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            if d2 > 0.80:
                col = ch_dd  # crisp recessed welt ring
            elif d2 < 0.22:
                col = ch_d   # inner curl dimple
            else:
                col = ch_l if (is_right and ny < 0) else (ch_m if ny < 0.1 else ch_d)
            c.px(x, y, col)

    # Matching arc of antique brass upholstery nailheads hugging BOTH scroll fronts!
    for a_i in range(7):
        ang = math.radians(-165 + a_i * 42)
        bx = round(cx_roll + math.cos(ang) * 7.8)
        by = round(fy + math.sin(ang) * 5.8)
        if by <= bot_y - 2:
            c.px(bx, by, PAL['brass_l'] if is_right else PAL['brass_m'])

    # Subtle vertical piping seam down front outer corner
    px_seam = cx_roll + side * (rx_roll - 1)
    c.line(px_seam, top_y + 6, px_seam, bot_y - 1, ch_ll if is_right else ch_m)


def draw_armchair(c: PixelCanvas):
    """Empty plush tufted antique oxblood wingback armchair (FIXED symmetrical scrolls & soft shadow!)."""
    ch_dd = hex_rgb('#140407')
    ch_d  = hex_rgb('#26080d')
    ch_m  = hex_rgb('#420e18')
    ch_l  = hex_rgb('#611624')
    ch_ll = hex_rgb('#852433')
    ch_hi = hex_rgb('#a83944')

    # Draw chair body on a separate temp canvas so add_pixel_outline NEVER outlines the floor shadow!
    body = PixelCanvas(c.w, c.h)

    # 1. Four tapered mahogany legs
    legs = [
        (56, 232, 62, 248, PAL['mah_dd']),
        (80, 235, 86, 254, PAL['mah_d']),
        (127, 234, 134, 250, PAL['mah_d']),
        (114, 232, 119, 246, PAL['mah_dd']),
    ]
    for lx0, ly0, lx1, ly1, base in legs:
        body.fill_poly([(lx0, ly0), (lx1, ly0), (lx1 - 1, ly1), (lx0 + 1, ly1)], base)
        body.line(lx0 + 1, ly0, lx0 + 2, ly1, PAL['mah_m'])
        body.rect(lx0 + 1, ly1 - 1, lx1 - 1, ly1 + 1, PAL['ink'])

    # 2. Smooth classic rounded Victorian wingback silhouette (NO jagged top-right notch!)
    back_poly = [
        (45, 162), (46, 151), (53, 144), (66, 142), (96, 142), (112, 144),
        (120, 151), (123, 163), (122, 198), (117, 212), (55, 212),
        (47, 194)
    ]
    body.fill_poly(back_poly, ch_d)

    # Smooth curved outer wings framing backrest
    wing_l = [(43, 162), (47, 150), (56, 144), (63, 147), (61, 184), (50, 190), (44, 178)]
    body.fill_poly(wing_l, ch_m)
    wing_r = [(107, 146), (115, 146), (122, 154), (123, 175), (115, 190), (105, 182)]
    body.fill_poly(wing_r, ch_l)

    # 3. Diamond-tufted inner backrest (soft buttons & warm firelight falloff)
    for y in range(145, 200):
        for x in range(58, 111):
            if (x < 60 and y < 151) or (x > 109 and y < 153):
                continue
            tx = (x - 58) % 13
            ty = (y - 146) % 13
            d_cen = math.hypot(tx - 6.5, ty - 6.5)
            crease = abs(tx - 6.5) + abs(ty - 6.5)
            lum = 0.44 + (x - 58) * 0.0055 - (y - 146) * 0.0028
            if d_cen < 1.5: col = ch_dd
            elif d_cen < 2.4: col = ch_d
            elif 7.8 < crease < 9.2: col = ch_d
            elif lum < 0.34: col = ch_d
            elif lum < 0.56: col = ch_m
            elif lum < 0.72: col = ch_l
            else: col = ch_ll
            body.px(x, y, col)

    # Smooth outer rolled wing piping & warm firelight rim
    body.line(48, 148, 56, 144, ch_l)
    body.line(43, 162, 47, 150, ch_l)
    body.line(115, 146, 122, 154, ch_hi)
    body.line(122, 154, 123, 174, ch_ll)

    # 4. Draped plaid tartan throw blanket over left-center backrest
    for y in range(143, 186):
        shift = int(round(math.sin((y - 143) * 0.09) * 1.8))
        x0, x1 = 60 + shift, 91 + shift
        if y == 185:
            for x in range(x0, x1, 2):
                body.px(x, y, PAL['pld_cr'])
                body.px(x, y + 1, PAL['pld_gy'])
            continue
        for x in range(x0, x1):
            bx, by = (x - x0) % 16, (y - 143) % 15
            hx, hy = bx >= 8, by >= 7
            col = PAL['pld_dk'] if (hx and hy) else (PAL['pld_lb'] if hx else (PAL['pld_bl'] if hy else PAL['pld_cr']))
            if bx in (3, 4) or by in (3, 4):
                col = lerp_col(col, PAL['pld_rs'], 0.35)
            fold = math.sin((x - x0) * 0.38) * 0.14
            if fold < -0.07: col = lerp_col(col, PAL['ink'], 0.24)
            elif fold > 0.07: col = lerp_col(col, hex_rgb('#ebe4dd'), 0.12)
            if x == x0 or x == x1 - 1:
                col = lerp_col(col, PAL['ink'], 0.35)
            body.px(x, y, col)

    # 5. Thick front apron seat base seamlessly bridging left & right arms
    for y in range(210, 236):
        for x in range(52, 136):
            val = 0.28 + (x - 52) / 135.0 - (y - 210) / 55.0
            b = BAYER4[y & 3, x & 3]
            col = ch_m if val > 0.44 + b * 0.09 else (ch_d if val > 0.18 + b * 0.09 else ch_dd)
            body.px(x, y, col)

    # Brass nailhead trim along lower front apron
    for sx in range(58, 132, 6):
        body.px(sx, 232, PAL['brass_m'])

    # 6. Plush rounded velvet seat cushion (rich volume — NOT a pitch-black void!)
    for y in range(193, 214):
        for x in range(62, 126):
            nx = (x - 94.0) / 32.0
            ny = (y - 203.5) / 10.5
            if nx * nx * 0.85 + ny * ny * 0.92 > 1.08:
                continue
            lum = 0.40 + (ny * 0.36) + (nx * 0.14) - 0.14 * max(0.0, 1.0 - (nx * nx + ny * ny) * 2.0)
            b = BAYER4[y & 3, x & 3]
            col = ch_dd if lum < 0.16 + b * 0.07 else (ch_d if lum < 0.32 + b * 0.07 else (ch_m if lum < 0.50 + b * 0.07 else (ch_l if lum < 0.70 + b * 0.07 else ch_ll)))
            body.px(x, y, col)
    # Crisp curved front cushion welt piping highlight
    body.line(66, 209, 122, 209, ch_ll)
    body.line(68, 210, 120, 210, ch_d)

    # 7. Symmetrical, grounded left & right scrolled armrests!
    _draw_scroll_arm(body, cx_roll=58, top_y=189, bot_y=231, rx_roll=11, is_right=False,
                     ch_dd=ch_dd, ch_d=ch_d, ch_m=ch_m, ch_l=ch_l, ch_ll=ch_ll, ch_hi=ch_hi)
    _draw_scroll_arm(body, cx_roll=129, top_y=189, bot_y=231, rx_roll=11, is_right=True,
                     ch_dd=ch_dd, ch_d=ch_d, ch_m=ch_m, ch_l=ch_l, ch_ll=ch_ll, ch_hi=ch_hi)

    # Crisp outline around armchair silhouette ONLY
    add_pixel_outline(body, ch_dd, diagonal=False)

    # Soft natural grounding shadow painted FIRST beneath the outlined chair (ZERO hard border!)
    c.fill_ellipse(92, 250, 44.0, 6.0, rgba(12, 5, 4, 130))
    c.fill_ellipse(92, 250, 36.0, 4.0, rgba(10, 4, 3, 95))
    c.alpha_composite(body)
