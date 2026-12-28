"""Background architecture, bookcase, bust, urn, curtain, chimney, mask, map, mantel, fireplace."""

import math
from palette import PixelCanvas, PAL, BAYER4, hash2, lerp_col, hex_rgb, rgba


def draw_walls_and_paneling(c: PixelCanvas):
    # Upper plaster frieze (y: 0..17) — smooth warm taupe plaster (no harsh speckle)
    c.ramp_rect(0, 0, 480, 17, [PAL['frieze_d'], PAL['frieze_m'], PAL['frieze_l']], vertical=True)
    for y in range(0, 17):
        for x in range(0, 480):
            wave = math.sin(x * 0.045) * 0.5 + math.cos(y * 0.25 + x * 0.02) * 0.5
            if wave > 0.72 and y > 4:
                c.px(x, y, lerp_col(PAL['frieze_m'], PAL['frieze_l'], 0.5))
            elif wave < -0.72:
                c.px(x, y, lerp_col(PAL['frieze_m'], PAL['frieze_d'], 0.5))

    # Subtle ceiling vignette shadow
    c.rect(0, 0, 480, 3, rgba(14, 7, 5, 165))
    c.rect(0, 3, 480, 5, rgba(14, 7, 5, 75))

    # Crown molding (y: 16..28)
    molding_rows = [
        (16, PAL['wal_dd']),
        (17, PAL['wal_d']),
        (18, PAL['wal_l']),
        (19, PAL['wal_ll']),
        (20, PAL['wal_d']),
        (21, PAL['wal_dd']),
        (22, PAL['wal_m']),
        (23, PAL['wal_l']),
        (24, PAL['wal_m']),
        (25, PAL['wal_d']),
        (26, PAL['wal_dd']),
        (27, rgba(16, 8, 6, 175)),
        (28, rgba(16, 8, 6, 95)),
    ]
    for y, col in molding_rows:
        c.rect(0, y, 480, y + 1, col)

    # Dark back wall behind left bookcase alcove
    c.ramp_rect(0, 26, 145, 222, [PAL['mah_dd'], PAL['mah_d']], vertical=True)

    # Right wall rich vertical tongue-and-groove walnut wainscoting (x: 238..480, y: 26..221)
    plank_w = 15
    for px0 in range(238, 480, plank_w):
        px1 = min(480, px0 + plank_w)
        p_idx = px0 // plank_w
        tone_shift = (hash2(p_idx, 3, 21) - 0.5) * 0.16
        for y in range(26, 221):
            vy = (y - 26) / 195.0
            amb = 1.0 - 0.38 * ((vy - 0.45) * 1.9) ** 2
            for x in range(px0, px1):
                lx = x - px0
                if lx == 0:
                    col = PAL['wal_dd']
                elif lx == 1:
                    col = PAL['wal_d']
                elif lx == 2:
                    col = lerp_col(PAL['wal_m'], PAL['wal_ll'], 0.65) if y > 29 else PAL['wal_d']
                elif lx == plank_w - 1:
                    col = PAL['wal_d']
                else:
                    g = math.sin(y * 0.065 + lx * 0.65 + p_idx * 2.3) * 0.5 + 0.5
                    g2 = math.sin(y * 0.19 - lx * 0.3 + p_idx * 1.1) * 0.5 + 0.5
                    val = (0.48 * g + 0.22 * g2 + 0.28 + tone_shift) * amb
                    b = BAYER4[y & 3, x & 3]
                    if val < 0.24 + b * 0.07:
                        col = PAL['wal_dd']
                    elif val < 0.48 + b * 0.07:
                        col = PAL['wal_d']
                    elif val < 0.74 + b * 0.07:
                        col = PAL['wal_m']
                    else:
                        col = PAL['wal_l']
                c.px(x, y, col)

        # Occasional subtle dark wood knot
        if hash2(p_idx, 9, 44) > 0.65:
            kx = px0 + 6 + int(hash2(p_idx, 12, 44) * 4)
            ky = 42 + int(hash2(p_idx, 15, 44) * 140)
            c.px(kx, ky, PAL['wal_dd'])
            c.px(kx, ky + 1, PAL['wal_dd'])

    # Moody shadow adjacent to chimney breast & far-right edge
    for dx in range(10):
        alpha = int(155 * (1 - dx / 10.0))
        c.rect(240 + dx, 26, 241 + dx, 221, rgba(12, 6, 5, alpha))
    for dx in range(14):
        alpha = int(105 * (dx / 14.0))
        c.rect(466 + dx, 26, 467 + dx, 221, rgba(10, 5, 4, alpha))

    # Chair rail trim peeking along left/right of TV
    c.rect(238, 178, 480, 180, PAL['wal_dd'])
    c.rect(238, 180, 480, 181, PAL['wal_m'])

    # Baseboard molding (y: 210..221)
    c.rect(238, 210, 480, 211, PAL['wal_ll'])
    c.rect(238, 211, 480, 212, PAL['wal_m'])
    c.rect(238, 212, 480, 218, PAL['wal_d'])
    c.rect(238, 218, 480, 221, PAL['wal_dd'])


def _draw_book_row(c: PixelCanvas, x0, x1, shelf_y, seed=0):
    """Rich moody shelf of varied leather-bound vintage books with subtle gold spine bands."""
    book_palettes = [
        (hex_rgb('#21090a'), hex_rgb('#471316'), hex_rgb('#6e2122')),  # deep crimson
        (hex_rgb('#0e1c15'), hex_rgb('#1e3b2b'), hex_rgb('#315c43')),  # deep forest
        (hex_rgb('#10192b'), hex_rgb('#203252'), hex_rgb('#38527d')),  # navy
        (hex_rgb('#2e190b'), hex_rgb('#573016'), hex_rgb('#804c26')),  # antique leather
        (hex_rgb('#33260e'), hex_rgb('#61481a'), hex_rgb('#8c6b29')),  # aged ochre
        (hex_rgb('#211021'), hex_rgb('#422042'), hex_rgb('#663466')),  # plum
        (hex_rgb('#0e2126'), hex_rgb('#1c3f47'), hex_rgb('#2f616b')),  # slate teal
        (hex_rgb('#42392d'), hex_rgb('#6e5f4b'), hex_rgb('#968369')),  # worn vellum
    ]
    x = x0
    idx = 0
    while x < x1 - 3:
        r = hash2(idx, shelf_y, seed)
        if r < 0.08 and x < x1 - 9:
            x += 3
            idx += 1
            continue
        bw = 3 + int(hash2(idx, shelf_y, seed + 1) * 4)
        if x + bw > x1:
            bw = x1 - x
        bh = 12 + int(hash2(idx, shelf_y, seed + 2) * 8)
        top_y = shelf_y - bh
        pal = book_palettes[int(hash2(idx, shelf_y, seed + 3) * len(book_palettes))]
        dk, md, lt = pal

        for by in range(top_y, shelf_y):
            for bx in range(x, x + bw):
                lx = bx - x
                if lx == 0:
                    col = dk
                elif lx == bw - 1:
                    col = lt if bw >= 4 else md
                else:
                    col = md
                if by < top_y + 3:
                    col = lerp_col(col, PAL['ink'], 0.42)
                c.px(bx, by, col)

        # Spine gold foil bands
        if hash2(idx, shelf_y, seed + 4) > 0.30:
            band_y = top_y + 4
            c.rect(x + 1, band_y, x + max(2, bw - 1), band_y + 1, PAL['brass_m'])
            if bh >= 16 and hash2(idx, shelf_y, seed + 5) > 0.45:
                c.rect(x + 1, shelf_y - 4, x + max(2, bw - 1), shelf_y - 3, PAL['brass_d'])
        # Top paper edges
        c.rect(x, top_y, x + bw, top_y + 1, hex_rgb('#8a7b62') if bw > 3 else md)
        x += bw
        idx += 1


def draw_marble_bust(c: PixelCanvas, ox, oy):
    """Hand-pixelated classical Roman marble bust on a grey slate plinth."""
    rows = [
        ".....######.....",
        "...##llllll##...",
        "..#lllhhhllml#..",
        "..#lhhllmlmmd#..",
        ".#lhlmmmmmmddd#.",
        ".#lhmhlhlmmdmd#.",
        ".#lhmdmmdmdmdd#.",
        "..#lmmmlmmddd#..",
        "..#lmddldmddd#..",
        "...#mmlllmdd#...",
        "...#lmmmdmdd#...",
        "....#mmdddd#....",
        "....#lmmddd#....",
        "...#llmmmddd#...",
        "..#lllmmmdddd#..",
        ".#llllmmmddddd#.",
        ".#llllmmddddd##.",
        "##gggggggggggg##",
        "#ggggGggggggggg#",
        "#ssssssssssssss#",
        "#SSSSSSSSSSSSSS#",
    ]
    cmap = {
        '#': PAL['ink'],
        'h': PAL['mar_hi'],
        'l': PAL['mar_l'],
        'm': PAL['mar_m'],
        'd': PAL['mar_d'],
        'g': PAL['urn_l'],
        'G': PAL['urn_hi'],
        's': PAL['urn_m'],
        'S': PAL['urn_d'],
    }
    c.stamp_map(ox, oy, rows, cmap)


def draw_bookcase(c: PixelCanvas):
    """Grand mahogany curved alcove library bookcase (x: 38..143, y: 24..220)."""
    c.rect(40, 30, 138, 212, PAL['mah_dd'])

    def pilaster(x0, w, shade=1.0):
        for y in range(26, 218):
            for x in range(x0, x0 + w):
                lx = x - x0
                if lx == 0 or lx == w - 1:
                    col = PAL['mah_dd']
                elif lx == 1:
                    col = PAL['mah_m']
                elif lx == 2 and w >= 8:
                    col = PAL['mah_l'] if shade > 0.8 else PAL['mah_m']
                elif lx == w - 2:
                    col = PAL['mah_d']
                elif lx == w // 2 and w >= 9:
                    col = PAL['mah_dd']
                else:
                    col = PAL['mah_d'] if y < 65 else PAL['mah_m']
                c.px(x, y, col)

    pilaster(40, 11, 0.9)
    pilaster(81, 10, 1.0)
    pilaster(129, 12, 1.0)

    # Top bookcase cornice architrave
    c.rect(36, 25, 142, 31, PAL['mah_d'])
    c.rect(36, 25, 142, 26, PAL['mah_l'])
    c.rect(38, 27, 141, 28, PAL['mah_m'])
    c.rect(38, 30, 141, 32, PAL['mah_dd'])

    left_bay = (51, 81)
    right_bay = (91, 129)
    shelves = [58, 86, 114, 146, 174]

    for i, sy in enumerate(shelves):
        c.rect(left_bay[0], sy - 26, left_bay[1], sy, PAL['ink'])
        c.rect(right_bay[0], sy - 26, right_bay[1], sy, PAL['ink'])
        _draw_book_row(c, left_bay[0] + 1, left_bay[1] - 1, sy, seed=100 + i * 17)
        if sy == 146:
            _draw_book_row(c, right_bay[0] + 1, 102, sy, seed=240)
            draw_marble_bust(c, 103, sy - 21)
            c.rect(121, sy - 11, 124, sy, PAL['brass_d'])
            c.rect(122, sy - 10, 123, sy - 1, PAL['brass_l'])
        else:
            _draw_book_row(c, right_bay[0] + 1, right_bay[1] - 1, sy, seed=300 + i * 23)

        for bx0, bx1 in (left_bay, right_bay):
            c.rect(bx0, sy, bx1, sy + 1, PAL['mah_l'])
            c.rect(bx0, sy + 1, bx1, sy + 3, PAL['mah_m'])
            c.rect(bx0, sy + 3, bx1, sy + 4, PAL['mah_dd'])
            c.rect(bx0, sy + 4, bx1, sy + 6, rgba(10, 4, 4, 155))

    # Decorative arched molding inside top alcove
    for x in range(left_bay[0], left_bay[1]):
        arch = int(3 * math.sin((x - left_bay[0]) / (left_bay[1] - left_bay[0]) * math.pi))
        c.rect(x, 31, x + 1, 35 - arch, PAL['mah_m'])
    for x in range(right_bay[0], right_bay[1]):
        arch = int(4 * math.sin((x - right_bay[0]) / (right_bay[1] - right_bay[0]) * math.pi))
        c.rect(x, 31, x + 1, 36 - arch, PAL['mah_m'])

    # Deep atmospheric recess shadow behind bookcase corners
    c.rect(39, 31, 41, 215, rgba(10, 4, 4, 165))
    c.rect(40, 26, 142, 42, rgba(10, 4, 4, 85))


def draw_pedestal_and_urn(c: PixelCanvas):
    """Carved mahogany pedestal & voluptuous classical slate amphora urn on left side."""
    # Pedestal cabinet (x: 15..52, y: 162..234)
    c.rect(15, 162, 52, 164, PAL['mah_l'])
    c.rect(15, 164, 52, 166, PAL['mah_m'])
    c.rect(16, 166, 51, 168, PAL['mah_dd'])
    c.ramp_rect(18, 168, 50, 224, [PAL['mah_d'], PAL['mah_m'], PAL['mah_d']], vertical=False)
    c.rect_outline(22, 174, 46, 217, PAL['mah_dd'])
    c.rect_outline(23, 175, 45, 216, PAL['mah_m'])
    c.rect(24, 176, 44, 215, PAL['mah_d'])
    c.rect(16, 224, 51, 226, PAL['mah_m'])
    c.rect(15, 226, 52, 232, PAL['mah_d'])
    c.rect(15, 232, 52, 234, PAL['mah_dd'])
    c.rect(15, 234, 54, 236, rgba(12, 6, 4, 140))

    # Voluptuous classical stone/slate amphora urn (centered cx=34, y: 92..162)
    cx = 34
    profile = {}
    for y in range(90, 162):
        t = (y - 90) / 71.0
        if y <= 94:
            # Flared lip rim
            hw = 10.5 - (y - 90) * 0.55
        elif y <= 104:
            # Thick graceful neck expanding to shoulder
            u = (y - 94) / 10.0
            hw = 8.2 + u * u * 7.8
        elif y <= 136:
            # Full rounded amphora belly
            u = (y - 104) / 32.0
            hw = 16.0 + 3.0 * math.sin(u * math.pi * 0.85) - (u ** 1.7) * 11.2
        elif y <= 148:
            # Fluted narrow stem
            u = (y - 136) / 12.0
            hw = 7.6 - 2.6 * math.sin(u * math.pi)
        else:
            # Broad stepped classical base
            u = (y - 148) / 13.0
            hw = 7.6 + u * 4.4
        profile[y] = hw

    # Twin bold arched handles
    for side in (-1, 1):
        for t_i in range(42):
            t = t_i / 41.0
            ang = math.pi * (0.08 + 0.96 * t)
            hx = cx + side * (11.2 + 7.2 * math.sin(ang))
            hy = 92 + 23 * t
            c.fill_ellipse(hx, hy, 1.9, 1.7, PAL['urn_d'] if side < 0 else PAL['urn_m'])
            c.px(int(hx), int(hy) - 1, PAL['urn_l'] if side < 0 else PAL['urn_hi'])
        c.px(cx + side * 14, 102, PAL['ink'])

    # Smooth cylindrical slate shading with subtle relief bands & cool-to-warm bounce
    for y, hw in profile.items():
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, hw)
            ny = (y - 114) / 35.0
            # Soft rounded stone form shading (key light upper-left)
            lum = 0.44 - nx * 0.30 - ny * 0.14 - (nx * nx) * 0.24
            # Soft specular sheen on upper-left belly curve
            d_spec = math.hypot((nx + 0.38) * 1.4, (y - 115) / 12.0)
            if d_spec < 1.0:
                lum += (1.0 - d_spec) * 0.34
            # Classical decorative carved shoulder band
            if 104 <= y <= 109:
                if y in (104, 109):
                    lum -= 0.16
                elif (x + y) % 4 == 0:
                    lum += 0.14
            # Subtle vertical patina striations
            lum += math.sin(x * 0.9 + y * 0.15) * 0.04 + (hash2(x // 2, y // 2, 77) - 0.5) * 0.07
            b = BAYER4[y & 3, x & 3]
            if x == x0 or x == x1:
                col = PAL['urn_dd']
            elif lum < 0.18 + b * 0.06:
                col = PAL['urn_dd']
            elif lum < 0.33 + b * 0.06:
                col = PAL['urn_d']
            elif lum < 0.50 + b * 0.06:
                col = PAL['urn_m']
            elif lum < 0.67 + b * 0.06:
                col = PAL['urn_l']
            elif lum < 0.84 + b * 0.06:
                col = PAL['urn_hi']
            else:
                col = PAL['urn_spec']
            # Subtle warm fireplace bounce on right contour
            if x >= x1 - 3 and 104 <= y <= 152:
                col = lerp_col(col, hex_rgb('#8c6b52'), 0.20)
            c.px(x, y, col)

    c.rect(cx - 10, 89, cx + 11, 90, PAL['urn_hi'])
    c.rect(cx - 7, 90, cx + 8, 91, PAL['ink'])
    c.rect(cx - 12, 162, cx + 13, 163, PAL['ink'])


def draw_curtain(c: PixelCanvas):
    """Heavy shadowed terracotta/rust brocade curtain along far-left edge (x: 0..29, y: 0..240)."""
    for y in range(0, 240):
        edge = 26.0 - 4.0 * math.sin(y * 0.025) + 2.8 * math.sin(y * 0.062)
        if y > 180:
            edge -= (y - 180) * 0.09
        w = int(round(edge))
        for x in range(0, max(0, w)):
            pleat = math.sin(x * 0.62 + math.sin(y * 0.022) * 1.4)
            fold = 0.5 + 0.5 * pleat
            # Delicate subtle brocade damask (much softer than harsh checkerboard)
            px_p = (x + int(pleat * 2)) % 10
            py_p = y % 14
            is_motif = (abs(px_p - 5) + abs(py_p - 7) == 2) or (px_p == 5 and py_p in (2, 12))
            lum = fold * 0.80 + (0.10 if y < 145 else -0.10)
            b = BAYER4[y & 3, x & 3]
            if x >= w - 2:
                col = PAL['cur_dd']
            elif is_motif and fold > 0.45:
                col = lerp_col(PAL['cur_l'], PAL['cur_gold'], 0.52) if fold > 0.68 else PAL['cur_l']
            elif lum < 0.22 + b * 0.09:
                col = PAL['cur_dd']
            elif lum < 0.44 + b * 0.09:
                col = PAL['cur_d']
            elif lum < 0.66 + b * 0.09:
                col = PAL['cur_m']
            elif lum < 0.86 + b * 0.09:
                col = PAL['cur_l']
            else:
                col = PAL['cur_hi']
            c.px(x, y, col)
        for dx in range(5):
            c.px(w + dx, y, rgba(12, 5, 4, int(145 * (1 - dx / 5.0))))

    # Subtle antique tie-back tassel cord
    c.rect(0, 174, 17, 177, PAL['brass_d'])
    c.rect(0, 174, 16, 175, PAL['brass_m'])
    c.fill_ellipse(16, 176, 2.0, 2.5, PAL['brass_m'])
    c.rect(14, 179, 18, 186, PAL['cur_gold'])


def draw_tribal_mask_and_spear(c: PixelCanvas):
    """Bold ceremonial carved wooden shield-mask hanging from mounted hunting spear."""
    cx = 191

    # Soft cast shadow behind spear & mask
    c.rect(138, 10, 245, 13, rgba(18, 10, 8, 125))
    for y in range(0, 56):
        hw = 23 * math.sin(min(1.0, max(0.0, (y + 10) / 64.0)) * math.pi)
        if y < 50:
            c.rect(int(cx - hw + 2), y + 2, int(cx + hw + 3), y + 3, rgba(20, 11, 8, 95))

    # Horizontal hunting spear shaft (x: 136..246, y: 7..10)
    c.rect(138, 7, 244, 10, PAL['wal_m'])
    c.rect(138, 7, 244, 8, PAL['stone_hi'])
    c.rect(138, 9, 244, 10, PAL['wal_dd'])
    for wx in (148, 152, 160, 222, 230, 234):
        c.rect(wx, 6, wx + 2, 11, PAL['stone_ll'] if wx in (152, 230) else PAL['wal_d'])
    c.fill_poly([(132, 8.5), (140, 6), (140, 11)], PAL['stone_hi'])
    c.fill_poly([(132, 8.5), (140, 8.5), (140, 11)], PAL['stone_d'])
    c.fill_poly([(250, 8.5), (242, 6), (242, 11)], PAL['stone_hi'])
    c.fill_poly([(250, 8.5), (242, 8.5), (242, 11)], PAL['stone_d'])

    # Hanging woven orange/amber tassels on left & right of mask
    for tx in (158, 220):
        c.rect(tx, 7, tx + 3, 12, PAL['cur_gold'])
        c.rect(tx - 1, 12, tx + 1, 24, PAL['cur_l'])
        c.rect(tx, 12, tx + 2, 22, PAL['cur_hi'])
        c.rect(tx + 2, 12, tx + 4, 25, PAL['cur_gold'])
        c.rect(tx + 4, 12, tx + 5, 21, PAL['cur_m'])
        c.px(tx, 24, PAL['brass_hi'])
        c.px(tx + 2, 25, PAL['brass_hi'])

    # Bold carved shield-mask (wider, richer bone-ivory & cedar contrast matching ref proportions)
    mask_h = 46
    for y in range(0, mask_h):
        ny = (y - 18.0) / 26.0
        # Classic oval shield silhouette tapering gracefully to chin
        if y < 6:
            hw = 17.5 + y * 0.6
        elif y < 22:
            hw = 21.0 - (y - 6) * 0.12
        else:
            t = (y - 22) / 23.0
            hw = 19.0 * (1.0 - t * 0.82)
        x0, x1 = int(round(cx - hw)), int(round(cx + hw))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, hw)
            ax = abs(x - cx)
            # Outer carved dark rim
            if x <= x0 + 1 or x >= x1 - 1 or y == mask_h - 1:
                col = PAL['wal_dd']
            # Central vertical carved nose/spine ridge
            elif ax <= 1:
                col = PAL['wal_ll'] if y % 4 != 0 else PAL['stone_hi']
            elif ax == 2:
                col = PAL['wal_d']
            # Upper brown forehead band with ivory triangles
            elif y < 17:
                if (y in (5, 11) and ax > 4) or (ax % 6 == 0 and y > 4):
                    col = PAL['wal_dd']
                elif (x + y) % 5 == 0 and ax > 3:
                    col = hex_rgb('#c8a26a')
                else:
                    col = PAL['wal_m'] if nx < 0.35 else PAL['wal_d']
            # Iconic pale bone-ivory lower cheeks with horizontal carved tribal slit markings!
            else:
                # Narrow dark almond eye slits
                if 18 <= y <= 20 and 5 <= ax <= 12:
                    col = PAL['ink']
                # Incised horizontal brow/cheek lines
                elif y in (23, 27, 31, 35) and 3 <= ax <= int(hw) - 3:
                    col = PAL['wal_m']
                # Dark slit mouth
                elif y == 36 and ax <= 6:
                    col = PAL['ink']
                # Sculpted bone-ivory face shading
                else:
                    lum = 0.72 - nx * 0.18 - abs(ny) * 0.15
                    if lum > 0.62:
                        col = hex_rgb('#e3d8c4')
                    elif lum > 0.44:
                        col = hex_rgb('#c7baa4')
                    else:
                        col = hex_rgb('#9c8e78')
            c.px(x, y, col)

    # Diagonal dark wooden support horns below mask chin
    c.line(cx - 10, 35, cx - 19, 51, PAL['wal_dd'])
    c.line(cx - 9, 35, cx - 18, 51, PAL['wal_d'])
    c.line(cx + 10, 35, cx + 19, 51, PAL['wal_dd'])
    c.line(cx + 9, 35, cx + 18, 51, PAL['wal_d'])


def draw_treasure_map(c: PixelCanvas):
    """Detailed vintage parchment river/island map above the mantel (x: 155..227, y: 58..100)."""
    x0, y0, x1, y1 = 155, 58, 227, 100
    c.rect(x0 + 2, y0 + 2, x1 + 2, y1 + 3, rgba(16, 8, 6, 135))
    c.rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1, PAL['wal_dd'])

    parch_d = hex_rgb('#ad9060')
    parch_m = hex_rgb('#cfb584')
    parch_l = hex_rgb('#e3d0a4')

    for y in range(y0, y1):
        for x in range(x0, x1):
            if (x == x0 or x == x1 - 1) and (y % 9 == 0):
                continue
            if (y == y0 or y == y1 - 1) and (x % 13 == 0):
                continue
            edge = min(x - x0, x1 - 1 - x, y - y0, y1 - 1 - y)
            n = hash2(x, y, 501)
            if edge < 2:
                col = parch_d
            elif edge < 4:
                col = parch_m if n > 0.35 else parch_d
            else:
                col = parch_l if n > 0.25 else parch_m
            c.px(x, y, col)

    ix0, iy0, ix1, iy1 = x0 + 4, y0 + 4, x1 - 4, y1 - 4
    grass_dd = hex_rgb('#143618')
    grass_d = hex_rgb('#215221')
    grass_m = hex_rgb('#35732c')
    grass_l = hex_rgb('#58913d')
    water_d = hex_rgb('#1c5078')
    water_m = hex_rgb('#2d79ad')
    water_l = hex_rgb('#63add4')
    shore = hex_rgb('#baa972')

    for y in range(iy0, iy1):
        for x in range(ix0, ix1):
            nx = (x - ix0) / float(ix1 - ix0)
            ny = (y - iy0) / float(iy1 - iy0)
            river_cx = 0.22 + 0.45 * ny + 0.12 * math.sin(ny * 7.2)
            rw = 0.055 + 0.025 * math.sin(ny * 10.0)
            dist_r = abs(nx - river_cx)
            trib_cx = 0.72 - 0.18 * ny + 0.04 * math.sin(ny * 12)
            dist_t = abs(nx - trib_cx) if ny > 0.42 else 9.0

            if dist_r < rw or dist_t < 0.026:
                d = min(dist_r / rw, dist_t / 0.026)
                col = water_l if d < 0.35 else (water_m if d < 0.72 else water_d)
            elif dist_r < rw + 0.032 or dist_t < 0.048:
                col = shore
            else:
                elev = (
                    math.sin(nx * 10.0 + ny * 4.0) * 0.3 +
                    math.cos(nx * 19.0 - ny * 13.0) * 0.25 +
                    hash2(x // 2, y // 2, 505) * 0.45
                )
                col = grass_dd if elev < 0.24 else (grass_d if elev < 0.50 else (grass_m if elev < 0.76 else grass_l))
            c.px(x, y, col)

    for mx, my in ((204, 69), (209, 67), (214, 70), (201, 74)):
        c.fill_poly([(mx - 3, my + 3), (mx, my - 2), (mx + 3, my + 3)], PAL['stone_l'])
        c.fill_poly([(mx, my - 2), (mx + 3, my + 3), (mx, my + 3)], PAL['stone_d'])
        c.px(mx, my - 2, PAL['mar_hi'])

    for fx, fy in ((165, 76), (168, 79), (171, 75), (163, 82), (178, 86), (195, 72), (198, 77), (214, 83)):
        c.px(fx, fy - 1, grass_dd)
        c.rect(fx - 1, fy, fx + 2, fy + 2, grass_dd)
        c.px(fx, fy, grass_l)

    trail = [(164, 90), (168, 88), (172, 85), (177, 83), (183, 82), (189, 80), (195, 83), (201, 86), (207, 88)]
    for i, (tx, ty) in enumerate(trail):
        if i % 2 == 0:
            c.px(tx, ty, hex_rgb('#6e2a1b'))
    rx, ry = 208, 88
    c.px(rx - 1, ry - 1, hex_rgb('#b8241d'))
    c.px(rx + 1, ry - 1, hex_rgb('#b8241d'))
    c.px(rx, ry, hex_rgb('#e03b2d'))
    c.px(rx - 1, ry + 1, hex_rgb('#b8241d'))
    c.px(rx + 1, ry + 1, hex_rgb('#b8241d'))
    for tx, ty in ((166, 70), (213, 76)):
        c.rect(tx, ty, tx + 2, ty + 2, hex_rgb('#8c1e16'))

    cx_r, cy_r = ix0 + 5, iy1 - 5
    c.px(cx_r, cy_r - 3, PAL['ink'])
    c.px(cx_r, cy_r + 3, PAL['ink'])
    c.px(cx_r - 3, cy_r, PAL['ink'])
    c.px(cx_r + 3, cy_r, PAL['ink'])
    c.line(cx_r, cy_r - 2, cx_r, cy_r + 2, parch_l)
    c.line(cx_r - 2, cy_r, cx_r + 2, cy_r, parch_l)
    c.px(cx_r, cy_r, hex_rgb('#a82c24'))

    for tx, ty in ((x0 + 1, y0 + 1), (x1 - 2, y0 + 1), (x0 + 1, y1 - 2), (x1 - 2, y1 - 2)):
        c.px(tx, ty, PAL['brass_hi'])


def draw_mantel_and_fireplace(c: PixelCanvas):
    """Chimney breast stone column (smooth warm plaster), 5 mini framed pics, brick hearth, grate, tools."""
    c.ramp_rect(144, 0, 239, 134, [PAL['stone_l'], PAL['stone_m'], PAL['stone_d']], vertical=True)
    # Soft painterly plaster weathering waves (no salt-and-pepper noise!)
    for y in range(0, 135):
        for x in range(144, 239):
            w = math.sin(x * 0.08 + y * 0.06) * 0.5 + math.cos(x * 0.03 - y * 0.11) * 0.5
            if w > 0.62:
                c.px(x, y, lerp_col(PAL['stone_m'], PAL['stone_l'], 0.45))
            elif w < -0.62:
                c.px(x, y, lerp_col(PAL['stone_m'], PAL['stone_d'], 0.45))

    # Left & right vertical pilasters
    for px0, side in ((142, 'L'), (233, 'R')):
        c.rect(px0, 0, px0 + 8, 222, PAL['stone_m'])
        c.rect(px0, 0, px0 + 1, 222, PAL['stone_ll'] if side == 'L' else PAL['stone_dd'])
        c.rect(px0 + 1, 0, px0 + 2, 222, PAL['stone_l'])
        c.rect(px0 + 6, 0, px0 + 7, 222, PAL['stone_d'])
        c.rect(px0 + 7, 0, px0 + 8, 222, PAL['stone_dd'])

    c.rect_outline(151, 52, 231, 114, PAL['stone_d'])
    c.rect_outline(152, 53, 230, 113, PAL['stone_l'])

    draw_tribal_mask_and_spear(c)
    draw_treasure_map(c)

    # Cozy Victorian mantel decor sitting on shelf (y: 112..134) — replaces the 5 tiny frames!
    # 1. Left antique brass taper candlestick (x=156, base y=134)
    def draw_candlestick(cx):
        # Soft cast shadow behind candlestick
        c.rect(cx - 2, 118, cx + 4, 134, rgba(18, 9, 6, 85))
        # Wide stepped brass saucer base
        c.rect(cx - 4, 132, cx + 5, 134, PAL['brass_d'])
        c.rect(cx - 3, 131, cx + 4, 132, PAL['brass_l'])
        c.px(cx - 2, 131, PAL['brass_hi'])
        # Turned slender stem & drip cup
        c.rect(cx - 1, 125, cx + 2, 131, PAL['brass_m'])
        c.px(cx, 126, PAL['brass_hi'])
        c.rect(cx - 2, 124, cx + 3, 126, PAL['brass_l'])
        c.px(cx - 1, 124, PAL['brass_spec'])
        # Ivory beeswax taper candle with subtle wax drip
        c.rect(cx - 1, 115, cx + 2, 124, hex_rgb('#dfd2b8'))
        c.rect(cx + 1, 115, cx + 2, 124, hex_rgb('#b8a686'))
        c.px(cx - 1, 115, hex_rgb('#fff5de'))
        c.px(cx - 2, 118, hex_rgb('#ebe0c8'))  # tiny wax drip
        c.px(cx - 2, 119, hex_rgb('#cbbba0'))
        # Dark wick (live animated flame is rendered in index.html at (cx, 112)!)
        c.px(cx, 114, PAL['ink'])

    draw_candlestick(155)
    draw_candlestick(227)

    # 2. Small leather-bound book stack & tiny brass magnifying/spyglass trinket (left of clock: x=163..179)
    c.rect(164, 130, 179, 134, hex_rgb('#214231'))  # dark forest bottom book
    c.rect(164, 130, 179, 131, hex_rgb('#45755a'))
    c.rect(165, 132, 178, 133, PAL['brass_l'])      # gold spine band
    c.rect(165, 126, 178, 130, hex_rgb('#5c231c'))  # crimson top book
    c.rect(165, 126, 178, 127, hex_rgb('#944034'))
    c.rect(167, 128, 176, 129, hex_rgb('#d8c7a3'))  # pages edge hint
    # Tiny brass inkwell sitting atop book stack
    c.rect(170, 122, 174, 126, PAL['brass_d'])
    c.rect(171, 122, 173, 125, PAL['brass_m'])
    c.px(171, 121, PAL['brass_hi'])
    # Tiny cream feather quill angling gracefully upward from inkwell
    c.line(172, 121, 176, 114, hex_rgb('#ebe2cf'))
    c.px(175, 115, hex_rgb('#c9bfa8'))
    c.px(176, 114, hex_rgb('#fff8ea'))

    # 3. Ornate carved mahogany & brass Victorian arched mantel clock (center x=191, y=111..134)
    c.rect(182, 113, 202, 135, rgba(16, 8, 6, 115))  # soft drop shadow
    # Tiny brass claw feet
    c.rect(183, 132, 185, 134, PAL['brass_l'])
    c.rect(197, 132, 199, 134, PAL['brass_l'])
    # Stepped mahogany plinth base
    c.rect(181, 130, 201, 133, PAL['mah_m'])
    c.rect(181, 130, 201, 131, PAL['mah_hi'])
    c.rect(182, 132, 200, 133, PAL['mah_dd'])
    # Main arched wooden clock case
    c.rect(183, 118, 199, 130, PAL['mah_m'])
    c.rect(183, 118, 184, 130, PAL['mah_l'])
    c.rect(198, 118, 199, 130, PAL['mah_dd'])
    c.fill_ellipse(191, 118, 8.0, 6.5, PAL['mah_m'])
    c.fill_ellipse(191, 118, 6.5, 5.2, PAL['mah_d'])
    # Top antique brass finial knob
    c.px(191, 110, PAL['brass_spec'])
    c.rect(190, 111, 193, 112, PAL['brass_l'])
    # Round cream enamel dial face with brass bezel ring
    c.fill_ellipse(191, 121, 5.2, 5.2, PAL['brass_l'])
    c.fill_ellipse(191, 121, 4.2, 4.2, hex_rgb('#f2e8d0'))
    # Crisp 12/3/6/9 dial ticks & tiny clock hands (10:10 classic aesthetic!)
    c.px(191, 118, PAL['ink'])
    c.px(191, 124, PAL['ink'])
    c.px(188, 121, PAL['ink'])
    c.px(194, 121, PAL['ink'])
    c.line(191, 121, 189, 119, PAL['ink'])
    c.line(191, 121, 193, 119, PAL['ink'])
    c.px(191, 121, PAL['brass_d'])
    # Lower carved brass keyhole / pendulum trim
    c.rect(189, 127, 193, 129, PAL['brass_d'])
    c.px(191, 128, PAL['brass_hi'])

    # 4. Potted trailing ivy / fern in small terracotta & brass planter (right of clock: x=204..219)
    # Terracotta pot resting at y=134
    c.fill_poly([(207, 127), (217, 127), (215, 134), (209, 134)], hex_rgb('#8c3d22'))
    c.line(208, 128, 209, 133, hex_rgb('#b85c37'))
    c.line(216, 128, 215, 133, hex_rgb('#522011'))
    c.rect(206, 125, 218, 127, hex_rgb('#a84d2a'))
    c.rect(206, 125, 218, 126, hex_rgb('#cf6f46'))
    # Lush layered sage-green & emerald fern/ivy fronds draping over pot lip!
    f_dd = hex_rgb('#1d3b1c')
    f_d  = hex_rgb('#2e5c29')
    f_m  = hex_rgb('#4a8239')
    f_l  = hex_rgb('#72ab4f')
    fronds = [
        (212, 120, f_d), (211, 118, f_m), (213, 117, f_l), (210, 116, f_l), (214, 119, f_m),
        (209, 121, f_d), (208, 119, f_m), (207, 122, f_dd), (206, 123, f_m), (205, 125, f_l),
        (215, 121, f_d), (216, 120, f_m), (217, 122, f_l), (218, 124, f_d), (219, 126, f_m),
        (211, 123, f_m), (213, 122, f_l), (214, 124, f_dd), (209, 124, f_l), (210, 125, f_m),
        (216, 125, f_l), (217, 127, f_d), (218, 128, f_m), (206, 127, f_d), (205, 128, f_dd),
    ]
    for fx, fy, col in fronds:
        c.rect(fx, fy, fx + 2, fy + 2, col)
    c.px(212, 117, hex_rgb('#9ed16b'))
    c.px(216, 121, hex_rgb('#9ed16b'))
    c.px(208, 120, hex_rgb('#9ed16b'))

    # Heavy molded mantelpiece shelf
    c.rect(141, 134, 242, 135, PAL['stone_hi'])
    c.rect(141, 135, 242, 137, PAL['wal_m'])
    c.rect(142, 137, 241, 139, PAL['wal_d'])
    c.rect(143, 139, 240, 141, PAL['wal_dd'])
    c.rect(148, 141, 235, 144, rgba(14, 7, 5, 145))

    # Brick fireplace surround — warmer, lower-contrast aged mortar so bricks look organic!
    bx0, by0, bx1, by1 = 149, 141, 233, 218
    fx0, fy0, fx1, fy1 = 166, 158, 216, 217
    c.rect(bx0, by0, bx1, by1, hex_rgb('#5c493b'))

    brick_h = 5
    brick_w = 11
    for row_i, y in enumerate(range(by0 + 1, by1, brick_h)):
        off = (brick_w // 2) if (row_i % 2 == 1) else 0
        if 147 <= y <= 152:
            continue
        for x in range(bx0 - off, bx1, brick_w):
            rx0, rx1 = max(bx0, x + 1), min(bx1, x + brick_w - 1)
            ry0, ry1 = y, min(by1, y + brick_h - 1)
            if rx1 <= rx0 or ry1 <= ry0:
                continue
            tone = hash2(x, y, 707)
            base = PAL['brk_d'] if tone < 0.28 else (PAL['brk_m'] if tone < 0.70 else PAL['brk_l'])
            for yy in range(ry0, ry1):
                for xx in range(rx0, rx1):
                    col = base
                    if yy == ry0:
                        col = lerp_col(col, PAL['brk_warm'], 0.20)
                    elif yy == ry1 - 1:
                        col = lerp_col(col, PAL['brk_dd'], 0.30)
                    if abs(xx - 191) < 28 and 152 <= yy <= 172:
                        col = lerp_col(col, PAL['soot'], 0.24)
                    c.px(xx, yy, col)

    # Soldier course vertical bricks directly above firebox opening
    for sx in range(bx0 + 1, bx1 - 1, 5):
        tone = hash2(sx, 148, 720)
        base = PAL['brk_l'] if tone > 0.55 else PAL['brk_m']
        if 168 <= sx <= 212:
            base = lerp_col(base, PAL['brk_d'], 0.22)
        c.rect(sx, 148, min(bx1 - 1, sx + 4), 156, base)
        c.rect(sx, 148, min(bx1 - 1, sx + 4), 149, PAL['brk_hi'])
        c.rect(sx, 155, min(bx1 - 1, sx + 4), 156, PAL['brk_dd'])

    # Carved dark stone inner bevel rim around firebox opening
    c.rect(fx0 - 2, fy0 - 2, fx1 + 2, fy0, PAL['iron_d'])
    c.rect(fx0 - 2, fy0, fx0, fy1, PAL['iron_d'])
    c.rect(fx1, fy0, fx1 + 2, fy1, PAL['iron_d'])

    # Deep sooty firebox interior with faint firelit back bricks
    c.rect(fx0, fy0, fx1, fy1, PAL['soot'])
    for row_i, y in enumerate(range(fy0 + 2, fy1, 5)):
        off = 5 if row_i % 2 else 0
        for x in range(fx0 + 2 - off, fx1 - 2, 10):
            rx0, rx1 = max(fx0 + 1, x + 1), min(fx1 - 1, x + 9)
            dist = math.hypot((rx0 + 4 - 191) / 28.0, (y - 200) / 36.0)
            col = lerp_col(hex_rgb('#5c2712'), PAL['soot'], min(1.0, dist * 0.90))
            c.rect(rx0, y, rx1, min(fy1 - 1, y + 4), col)

    for dx in range(6):
        c.rect(fx0 + dx, fy0 + dx, fx0 + dx + 1, fy1, rgba(22, 11, 8, 220))
        c.rect(fx1 - 1 - dx, fy0 + dx, fx1 - dx, fy1, rgba(22, 11, 8, 220))

    # Stone hearth slab floor
    c.rect(147, 217, 235, 219, PAL['stone_l'])
    c.rect(147, 219, 235, 222, PAL['stone_m'])
    c.rect(147, 222, 235, 224, PAL['stone_d'])
    c.rect(147, 224, 235, 225, PAL['ink'])

    # Glowing ash bed & embers beneath logs
    for y in range(211, 217):
        for x in range(169, 213):
            n = hash2(x, y, 811)
            if y >= 213 and n > 0.62:
                c.px(x, y, PAL['emb_l'] if n > 0.84 else PAL['emb_m'])
            elif n > 0.35:
                c.px(x, y, PAL['iron_m'])
            else:
                c.px(x, y, PAL['iron_d'])

    # Stacked charred split logs inside grate
    c.line(174, 208, 206, 203, PAL['wal_dd'])
    c.line(174, 209, 207, 204, PAL['wal_d'])
    c.line(175, 210, 207, 205, PAL['emb_m'])
    c.line(175, 211, 206, 206, PAL['emb_l'])
    c.fill_poly([(173, 212), (176, 206), (195, 200), (197, 205)], PAL['wal_d'])
    c.line(176, 206, 195, 200, PAL['emb_hi'])
    c.line(175, 211, 196, 204, PAL['emb_l'])
    c.fill_poly([(187, 204), (206, 206), (208, 212), (186, 211)], PAL['wal_dd'])
    c.line(187, 204, 206, 206, PAL['emb_hi'])
    c.line(188, 210, 205, 211, PAL['emb_l'])
    c.rect(175, 207, 207, 213, PAL['wal_d'])
    c.rect(175, 207, 207, 209, PAL['emb_m'])
    c.rect(176, 208, 206, 210, PAL['emb_hi'])
    c.fill_ellipse(175, 210, 2.0, 2.8, PAL['wal_m'])
    c.fill_ellipse(207, 210, 2.0, 2.8, PAL['wal_m'])
    c.px(175, 210, PAL['emb_l'])
    c.px(207, 210, PAL['emb_m'])

    # Cast-iron fireplace grate
    c.rect(169, 214, 213, 215, PAL['iron_m'])
    c.rect(171, 215, 174, 217, PAL['iron_d'])
    c.rect(208, 215, 211, 217, PAL['iron_d'])
    for gx in range(171, 212, 5):
        c.rect(gx, 204, gx + 2, 215, PAL['iron_d'])
        c.px(gx, 204, PAL['iron_hi'])
        c.px(gx + 1, 206, PAL['iron_l'])
        c.px(gx + 1, 209, PAL['emb_l'])
    c.rect(169, 204, 213, 205, PAL['iron_l'])
    c.rect(169, 205, 213, 206, PAL['iron_dd'])
    c.rect(168, 200, 170, 205, PAL['iron_l'])
    c.rect(212, 200, 214, 205, PAL['iron_l'])

    # Wrought-iron fireplace tool set standing right of hearth
    c.fill_ellipse(229, 222, 7.5, 2.5, PAL['iron_dd'])
    c.fill_ellipse(229, 221, 6.8, 2.0, PAL['iron_m'])
    c.px(227, 220, PAL['iron_hi'])
    c.rect(228, 165, 230, 221, PAL['iron_d'])
    c.rect(228, 165, 229, 220, PAL['iron_l'])
    c.fill_ellipse(229, 164, 2.2, 1.8, PAL['brass_l'])
    c.px(228, 163, PAL['brass_hi'])
    c.rect(221, 171, 237, 173, PAL['iron_m'])
    c.px(221, 171, PAL['brass_l'])
    c.px(236, 171, PAL['brass_l'])
    c.rect(222, 172, 224, 216, PAL['iron_d'])
    c.px(222, 170, PAL['brass_hi'])
    c.px(222, 215, PAL['iron_hi'])
    c.rect(225, 172, 226, 212, PAL['iron_l'])
    c.rect(224, 212, 228, 219, PAL['iron_m'])
    c.px(225, 213, PAL['iron_hi'])
    c.line(232, 172, 232, 215, PAL['iron_d'])
    c.line(233, 172, 234, 216, PAL['iron_l'])
    c.rect(236, 172, 237, 210, PAL['iron_m'])
    c.fill_poly([(234, 210), (239, 210), (240, 219), (233, 219)], PAL['wal_m'])
    for bx in range(234, 240, 2):
        c.line(bx, 211, bx, 219, PAL['wal_ll'])
