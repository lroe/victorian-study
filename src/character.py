"""Standalone crisp pixel-art gentleman character sprites (refined proportions & velvet shading)."""

import math
from palette import PixelCanvas, BAYER4, hex_rgb, rgba, add_pixel_outline

CHAR_PAL = {
    'out':    hex_rgb('#160609'),

    # Skin ramp (warm peach/tan, firelit right side)
    'sk_dd':  hex_rgb('#804a34'),
    'sk_d':   hex_rgb('#ab694a'),
    'sk_m':   hex_rgb('#d49068'),
    'sk_l':   hex_rgb('#ebb58a'),
    'sk_hi':  hex_rgb('#fad5b2'),

    # Hair & glorious handlebar mustache (warm sandy-blond / honey brown)
    'hr_dd':  hex_rgb('#3a2311'),
    'hr_d':   hex_rgb('#5c391b'),
    'hr_m':   hex_rgb('#8a5a2a'),
    'hr_l':   hex_rgb('#b88649'),
    'hr_hi':  hex_rgb('#dec27d'),

    # Rich burgundy velvet smoking suit (deep wine shadows + fiery right rim!)
    'st_dd':  hex_rgb('#2b050f'),
    'st_d':   hex_rgb('#4a0b1a'),
    'st_m':   hex_rgb('#731428'),
    'st_l':   hex_rgb('#9c2238'),
    'st_ll':  hex_rgb('#bf3749'),
    'st_hi':  hex_rgb('#de585c'),

    # Crisp ivory dress shirt
    'sh_d':   hex_rgb('#aba6ab'),
    'sh_m':   hex_rgb('#d6d3d0'),
    'sh_l':   hex_rgb('#f0ede7'),
    'sh_hi':  hex_rgb('#fffdf7'),

    # Leather oxford shoes
    'sho_dd': hex_rgb('#1f0d07'),
    'sho_d':  hex_rgb('#3b1b0e'),
    'sho_m':  hex_rgb('#633018'),
    'sho_l':  hex_rgb('#8c4923'),
    'sho_hi': hex_rgb('#b86e3b'),

    # Smoking pipe & eyes
    'pipe_d': hex_rgb('#1a100c'),
    'pipe_m': hex_rgb('#422315'),
    'pipe_l': hex_rgb('#733f24'),
    'emb':    hex_rgb('#ff8c26'),
    'eye':    hex_rgb('#1a100e'),
    'eye_w':  hex_rgb('#ebe4dc'),
}


def _draw_gentleman_head(c: PixelCanvas, cx, cy):
    """Handsome sculpted Victorian gentleman head — fuller hair, tucked ears, crisp mustache."""
    # Sleek tucked ears (1px projection)
    c.rect(cx - 7, cy - 1, cx - 6, cy + 3, CHAR_PAL['sk_d'])
    c.rect(cx + 6, cy - 1, cx + 7, cy + 3, CHAR_PAL['sk_m'])

    # Neck
    c.rect(cx - 3, cy + 7, cx + 3, cy + 13, CHAR_PAL['sk_d'])
    c.rect(cx - 2, cy + 7, cx + 3, cy + 13, CHAR_PAL['sk_m'])
    c.rect(cx + 1, cy + 8, cx + 3, cy + 13, CHAR_PAL['sk_l'])

    # Clean sculpted face oval (6.2 x 8.5)
    for y in range(cy - 9, cy + 9):
        for x in range(cx - 6, cx + 7):
            nx = (x - cx) / 6.2
            ny = (y - cy) / 8.5
            # Slight tapered masculine jaw
            jaw = 0.85 if ny > 0.35 else 1.0
            if (nx / jaw) ** 2 + ny * ny > 1.0:
                continue
            lum = 0.48 + nx * 0.34 - ny * 0.14
            if ny > 0.58:
                lum -= 0.18
            if lum < 0.22:
                col = CHAR_PAL['sk_dd']
            elif lum < 0.44:
                col = CHAR_PAL['sk_d']
            elif lum < 0.68:
                col = CHAR_PAL['sk_m']
            elif lum < 0.86:
                col = CHAR_PAL['sk_l']
            else:
                col = CHAR_PAL['sk_hi']
            c.px(x, y, col)

    # Chin shadow
    c.rect(cx - 3, cy + 6, cx + 3, cy + 7, CHAR_PAL['sk_d'])
    c.rect(cx - 2, cy + 7, cx + 2, cy + 8, CHAR_PAL['sk_dd'])

    # Fuller sculpted side-parted sandy-blond hair crown (rounded top, zero flat cut!)
    hair_rows = [
        "....hhllh....",
        "..hhllLLllh..",
        ".hLLlhhllLLh.",
        ".hLlHhhHHHlh.",
        ".hHH.....Hdh.",
        ".hH.......dd.",
        ".h.........d.",
    ]
    hcmap = {
        'h': CHAR_PAL['hr_d'],
        'H': CHAR_PAL['hr_dd'],
        'l': CHAR_PAL['hr_l'],
        'L': CHAR_PAL['hr_hi'],
        'd': CHAR_PAL['hr_m'],
    }
    c.stamp_map(cx - 6, cy - 11, hair_rows, hcmap)
    # Soft side-part wave highlight
    c.line(cx - 3, cy - 9, cx + 2, cy - 10, CHAR_PAL['hr_hi'])
    c.line(cx - 4, cy - 8, cx + 3, cy - 8, CHAR_PAL['hr_l'])
    # Subtle sideburns
    c.rect(cx - 6, cy - 4, cx - 5, cy + 1, CHAR_PAL['hr_d'])
    c.rect(cx + 5, cy - 4, cx + 6, cy + 1, CHAR_PAL['hr_m'])

    # Clean attentive brows & eyes (crisp dark irises, subtle eye white!)
    c.rect(cx - 4, cy - 4, cx - 1, cy - 3, CHAR_PAL['hr_d'])
    c.rect(cx + 1, cy - 4, cx + 4, cy - 3, CHAR_PAL['hr_m'])
    c.px(cx - 3, cy - 2, CHAR_PAL['eye_w'])
    c.px(cx - 2, cy - 2, CHAR_PAL['eye'])
    c.px(cx + 2, cy - 2, CHAR_PAL['eye_w'])
    c.px(cx + 3, cy - 2, CHAR_PAL['eye'])
    c.px(cx - 2, cy - 1, CHAR_PAL['sk_d'])
    c.px(cx + 2, cy - 1, CHAR_PAL['sk_d'])

    # Sculpted nose bridge & tip
    c.line(cx, cy - 3, cx, cy + 1, CHAR_PAL['sk_l'])
    c.px(cx + 1, cy, CHAR_PAL['sk_hi'])
    c.px(cx, cy + 1, CHAR_PAL['sk_hi'])
    c.px(cx - 1, cy + 1, CHAR_PAL['sk_d'])

    # Iconic groomed handlebar mustache right under the nose!
    mus_rows = [
        "..mLLllLLm..",
        ".mMLLmmLLMm.",
        "dMMd....dMMd",
        ".dd......dd.",
    ]
    mcmap = {
        'd': CHAR_PAL['hr_dd'],
        'm': CHAR_PAL['hr_d'],
        'M': CHAR_PAL['hr_m'],
        'l': CHAR_PAL['hr_l'],
        'L': CHAR_PAL['hr_hi'],
    }
    c.stamp_map(cx - 6, cy + 2, mus_rows, mcmap)
    c.rect(cx - 2, cy + 5, cx + 2, cy + 6, CHAR_PAL['sk_dd'])


def _shade_suit(c: PixelCanvas, x, y, nx, ny):
    """Hue-shifted velvet burgundy suit shading with warm firelight rim on right side."""
    lum = 0.42 + nx * 0.36 - ny * 0.14
    b = BAYER4[y & 3, x & 3]
    if lum < 0.18 + b * 0.06:
        col = CHAR_PAL['st_dd']
    elif lum < 0.36 + b * 0.06:
        col = CHAR_PAL['st_d']
    elif lum < 0.58 + b * 0.06:
        col = CHAR_PAL['st_m']
    elif lum < 0.78 + b * 0.06:
        col = CHAR_PAL['st_l']
    elif lum < 0.92 + b * 0.06:
        col = CHAR_PAL['st_ll']
    else:
        col = CHAR_PAL['st_hi']
    c.px(x, y, col)


def draw_sitting_gentleman():
    """
    Isolated sitting gentleman sprite positioned cleanly inside the wingback armchair.
    Returns (sprite_canvas, shadow_canvas, anchor_info_dict).
    """
    OX, OY = 60, 140
    SW, SH = 94, 118
    c = PixelCanvas(SW, SH)
    sh = PixelCanvas(SW, SH)

    def lx(rx): return rx - OX
    def ly(ry): return ry - OY

    # Soft contact shadows behind character onto chair cushion & rug
    sh.fill_ellipse(lx(95), ly(207), 20.0, 6.0, rgba(16, 4, 8, 130))
    sh.fill_ellipse(lx(95), ly(185), 13.0, 15.0, rgba(16, 4, 8, 85))
    sh.fill_ellipse(lx(118), ly(250), 9.0, 2.5, rgba(14, 6, 4, 150))
    sh.fill_ellipse(lx(131), ly(188), 5.0, 2.5, rgba(16, 4, 8, 115))

    # ---- 1. Back / lower hanging leg (planted foot on rug edge) ----
    c.fill_poly([
        (lx(83), ly(203)), (lx(113), ly(205)),
        (lx(116), ly(214)), (lx(85), ly(214))
    ], CHAR_PAL['st_d'])
    for y in range(ly(212), ly(244)):
        for x in range(lx(110), lx(119)):
            nx = (x - lx(114.5)) / 4.5
            _shade_suit(c, x, y, nx - 0.12, 0.22)
    c.rect(lx(112), ly(243), lx(118), ly(245), CHAR_PAL['out'])
    # Subtle soft shadow directly under crossed knee where calf meets back leg
    c.rect(lx(110), ly(213), lx(118), ly(215), CHAR_PAL['st_dd'])
    # Polished planted oxford shoe
    c.fill_poly([
        (lx(110), ly(245)), (lx(118), ly(245)),
        (lx(127), ly(248)), (lx(127), ly(251)), (lx(110), ly(251))
    ], CHAR_PAL['sho_m'])
    c.line(lx(113), ly(246), lx(125), ly(248), CHAR_PAL['sho_hi'])
    c.rect(lx(110), ly(250), lx(127), ly(251), CHAR_PAL['sho_dd'])

    # ---- 2. Tailored slimmer torso & burgundy velvet smoking jacket ----
    torso_poly = [
        (lx(81), ly(173)), (lx(87), ly(167)), (lx(102), ly(167)),
        (lx(108), ly(173)), (lx(109), ly(203)), (lx(80), ly(204))
    ]
    c.fill_poly(torso_poly, CHAR_PAL['st_m'])
    for y in range(ly(167), ly(205)):
        for x in range(lx(80), lx(110)):
            if c.get(x, y)[3] > 0:
                nx = (x - lx(94.5)) / 14.5
                ny = (y - ly(186)) / 18.0
                _shade_suit(c, x, y, nx, ny)

    # Crisp ivory shirt front V-opening
    shirt_poly = [
        (lx(89), ly(167)), (lx(99), ly(167)),
        (lx(100), ly(197)), (lx(92), ly(199)), (lx(88), ly(182))
    ]
    c.fill_poly(shirt_poly, CHAR_PAL['sh_l'])
    for y in range(ly(167), ly(200)):
        for x in range(lx(88), lx(101)):
            if c.get(x, y) == CHAR_PAL['sh_l']:
                if x < lx(91):
                    c.px(x, y, CHAR_PAL['sh_m'])
                elif x > lx(97):
                    c.px(x, y, CHAR_PAL['sh_hi'])
    for by in (177, 184, 191):
        c.px(lx(94), ly(by), CHAR_PAL['sh_d'])

    # Notched velvet lapels
    c.fill_poly([(lx(87), ly(167)), (lx(91), ly(168)), (lx(93), ly(192)), (lx(85), ly(182))], CHAR_PAL['st_l'])
    c.line(lx(87), ly(168), lx(92), ly(190), CHAR_PAL['st_hi'])
    c.fill_poly([(lx(98), ly(167)), (lx(102), ly(168)), (lx(103), ly(184)), (lx(97), ly(194))], CHAR_PAL['st_ll'])
    c.line(lx(100), ly(168), lx(101), ly(184), CHAR_PAL['st_hi'])
    # White pocket square
    c.fill_poly([(lx(101), ly(180)), (lx(105), ly(179)), (lx(105), ly(182)), (lx(102), ly(182))], CHAR_PAL['sh_l'])

    # ---- 3. Crossed foreground leg (clean smooth velvet crease highlight!) ----
    thigh_poly = [
        (lx(80), ly(200)), (lx(112), ly(197)),
        (lx(117), ly(206)), (lx(83), ly(212))
    ]
    c.fill_poly(thigh_poly, CHAR_PAL['st_l'])
    for y in range(ly(196), ly(213)):
        for x in range(lx(80), lx(118)):
            if y < ly(213) and c.get(x, y)[3] > 0:
                ny = (y - ly(199)) / 12.0
                _shade_suit(c, x, y, 0.36 - ny * 0.50, ny - 0.45)
    # Crisp shadow crease separating jacket waist from upper crossed thigh
    c.line(lx(81), ly(200), lx(104), ly(197), CHAR_PAL['st_dd'])

    shin_poly = [
        (lx(110), ly(197)), (lx(118), ly(198)),
        (lx(142), ly(223)), (lx(135), ly(229))
    ]
    c.fill_poly(shin_poly, CHAR_PAL['st_l'])
    for y in range(ly(197), ly(230)):
        for x in range(lx(110), lx(143)):
            if c.get(x, y) == CHAR_PAL['st_l']:
                ny = (y - ly(197)) / 33.0
                nx = (x - lx(110)) / 33.0
                lit = 0.66 - abs((nx - ny) * 2.1) + 0.20 * (nx > ny)
                col = CHAR_PAL['st_hi'] if lit > 0.72 else (CHAR_PAL['st_ll'] if lit > 0.52 else (CHAR_PAL['st_l'] if lit > 0.32 else (CHAR_PAL['st_m'] if lit > 0.14 else CHAR_PAL['st_d'])))
                c.px(x, y, col)
    c.line(lx(116), ly(199), lx(141), ly(223), CHAR_PAL['st_hi'])
    # Sock & suspended oxford shoe
    c.fill_poly([(lx(136), ly(226)), (lx(142), ly(222)), (lx(144), ly(225)), (lx(139), ly(229))], CHAR_PAL['out'])
    c.fill_poly([
        (lx(138), ly(228)), (lx(144), ly(223)),
        (lx(149), ly(230)), (lx(146), ly(235)), (lx(140), ly(233))
    ], CHAR_PAL['sho_m'])
    c.line(lx(143), ly(224), lx(148), ly(230), CHAR_PAL['sho_hi'])
    c.line(lx(138), ly(228), lx(142), ly(233), CHAR_PAL['sho_dd'])

    # ---- 4. Viewer-left arm bent up holding classic briarwood smoking pipe ----
    c.fill_poly([(lx(79), ly(171)), (lx(86), ly(173)), (lx(81), ly(198)), (lx(72), ly(197))], CHAR_PAL['st_m'])
    c.fill_poly([(lx(72), ly(192)), (lx(90), ly(185)), (lx(92), ly(192)), (lx(75), ly(200))], CHAR_PAL['st_l'])
    c.line(lx(79), ly(172), lx(72), ly(195), CHAR_PAL['st_dd'])
    c.line(lx(74), ly(199), lx(91), ly(192), CHAR_PAL['st_d'])
    c.line(lx(74), ly(192), lx(89), ly(186), CHAR_PAL['st_ll'])
    c.rect(lx(87), ly(185), lx(89), ly(192), CHAR_PAL['sh_l'])

    # Pipe angling gracefully up toward mouth
    pipe_bowl_x, pipe_bowl_y = lx(96), ly(179)
    c.line(lx(91), ly(183), pipe_bowl_x, pipe_bowl_y + 2, CHAR_PAL['pipe_d'])
    c.line(lx(90), ly(175), lx(92), ly(183), CHAR_PAL['pipe_d'])
    c.rect(pipe_bowl_x - 2, pipe_bowl_y - 2, pipe_bowl_x + 2, pipe_bowl_y + 3, CHAR_PAL['pipe_m'])
    c.rect(pipe_bowl_x - 1, pipe_bowl_y - 2, pipe_bowl_x + 1, pipe_bowl_y + 1, CHAR_PAL['pipe_l'])
    c.px(pipe_bowl_x, pipe_bowl_y - 2, CHAR_PAL['emb'])
    c.px(pipe_bowl_x + 1, pipe_bowl_y - 2, hex_rgb('#ffcf75'))

    # Clasped hand holding pipe stem
    c.fill_ellipse(lx(91), ly(188), 3.3, 2.7, CHAR_PAL['sk_m'])
    c.px(lx(90), ly(186), CHAR_PAL['sk_l'])
    c.px(lx(92), ly(186), CHAR_PAL['sk_l'])

    # ---- 5. Viewer-right arm draped smoothly onto rolled armrest ----
    arm_r = [
        (lx(103), ly(169)), (lx(110), ly(173)),
        (lx(131), ly(187)), (lx(126), ly(192)), (lx(106), ly(182))
    ]
    c.fill_poly(arm_r, CHAR_PAL['st_l'])
    c.line(lx(108), ly(171), lx(130), ly(187), CHAR_PAL['st_hi'])
    c.line(lx(107), ly(182), lx(125), ly(191), CHAR_PAL['st_d'])
    c.line(lx(125), ly(186), lx(128), ly(190), CHAR_PAL['sh_hi'])
    hand_r = [(lx(126), ly(187)), (lx(133), ly(187)), (lx(135), ly(192)), (lx(130), ly(194)), (lx(126), ly(191))]
    c.fill_poly(hand_r, CHAR_PAL['sk_m'])
    c.line(lx(127), ly(187), lx(133), ly(187), CHAR_PAL['sk_hi'])

    # ---- 6. Sculpted Gentleman Head (seated naturally on shoulders) ----
    _draw_gentleman_head(c, lx(94), ly(157))

    add_pixel_outline(c, CHAR_PAL['out'], diagonal=False)

    anchor = {
        'room_x': OX,
        'room_y': OY,
        'width': SW,
        'height': SH,
        'pipe_tip_room_x': OX + pipe_bowl_x,
        'pipe_tip_room_y': OY + pipe_bowl_y - 3,
        'seat_center_room_x': 94,
        'seat_center_room_y': 205,
        'planted_foot_room_x': 118,
        'planted_foot_room_y': 250,
    }
    return c, sh, anchor


def draw_standing_gentleman():
    """Matching standing idle pose — rounded tailored shoulders, crisp proportions, ready to animate!"""
    SW, SH = 54, 118
    c = PixelCanvas(SW, SH)
    cx = SW // 2

    # Oxford shoes
    c.fill_poly([(cx - 10, 108), (cx - 2, 108), (cx - 1, 113), (cx - 12, 113)], CHAR_PAL['sho_m'])
    c.line(cx - 10, 109, cx - 2, 109, CHAR_PAL['sho_hi'])
    c.rect(cx - 12, 112, cx - 1, 113, CHAR_PAL['sho_dd'])
    c.fill_poly([(cx + 2, 108), (cx + 11, 108), (cx + 14, 113), (cx + 2, 113)], CHAR_PAL['sho_m'])
    c.line(cx + 3, 109, cx + 12, 110, CHAR_PAL['sho_hi'])
    c.rect(cx + 2, 112, cx + 14, 113, CHAR_PAL['sho_dd'])

    # Tailored trousers
    for lx0, lx1, sh_off in ((cx - 9, cx - 1, -0.22), (cx + 1, cx + 10, 0.22)):
        for y in range(66, 108):
            for x in range(lx0, lx1):
                nx = (x - (lx0 + lx1) * 0.5) / 4.5
                _shade_suit(c, x, y, nx + sh_off, (y - 66) / 42.0 - 0.5)

    # Rounded-shoulder tailored jacket
    jacket_poly = [
        (cx - 12, 34), (cx - 7, 27), (cx + 7, 27), (cx + 12, 34),
        (cx + 13, 70), (cx - 13, 70)
    ]
    c.fill_poly(jacket_poly, CHAR_PAL['st_m'])
    for y in range(27, 71):
        for x in range(cx - 13, cx + 14):
            if c.get(x, y)[3] > 0:
                nx = (x - cx) / 13.0
                ny = (y - 48) / 22.0
                _shade_suit(c, x, y, nx, ny)
    c.line(cx, 54, cx, 70, CHAR_PAL['st_dd'])
    c.px(cx + 1, 56, CHAR_PAL['st_hi'])

    # Ivory shirt V-front & lapels
    c.fill_poly([(cx - 5, 27), (cx + 5, 27), (cx + 2, 50), (cx - 2, 50)], CHAR_PAL['sh_l'])
    c.fill_poly([(cx - 7, 27), (cx - 3, 28), (cx - 1, 52), (cx - 8, 42)], CHAR_PAL['st_l'])
    c.line(cx - 6, 28, cx - 2, 50, CHAR_PAL['st_hi'])
    c.fill_poly([(cx + 3, 28), (cx + 7, 27), (cx + 8, 42), (cx + 1, 52)], CHAR_PAL['st_ll'])
    c.line(cx + 5, 28, cx + 6, 41, CHAR_PAL['st_hi'])

    # Left bent arm holding pipe
    c.fill_poly([(cx - 11, 32), (cx - 17, 51), (cx - 10, 56), (cx - 7, 37)], CHAR_PAL['st_d'])
    c.fill_poly([(cx - 16, 49), (cx - 4, 48), (cx - 3, 54), (cx - 15, 56)], CHAR_PAL['st_l'])
    c.rect(cx - 5, 48, cx - 3, 54, CHAR_PAL['sh_l'])
    c.fill_ellipse(cx - 1, 51, 3.0, 2.6, CHAR_PAL['sk_m'])
    c.line(cx + 1, 47, cx + 6, 43, CHAR_PAL['pipe_d'])
    c.rect(cx + 5, 41, cx + 8, 45, CHAR_PAL['pipe_m'])
    c.px(cx + 6, 41, CHAR_PAL['emb'])

    # Right relaxed arm with rounded shoulder
    c.fill_poly([(cx + 9, 31), (cx + 13, 33), (cx + 16, 40), (cx + 17, 63), (cx + 10, 63)], CHAR_PAL['st_l'])
    c.line(cx + 14, 36, cx + 16, 62, CHAR_PAL['st_hi'])
    c.rect(cx + 10, 62, cx + 16, 64, CHAR_PAL['sh_hi'])
    c.fill_ellipse(cx + 13, 67, 3.0, 3.6, CHAR_PAL['sk_m'])
    c.px(cx + 14, 66, CHAR_PAL['sk_l'])

    _draw_gentleman_head(c, cx, 17)
    add_pixel_outline(c, CHAR_PAL['out'], diagonal=False)
    return c
