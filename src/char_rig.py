"""
Disney-principle pixel-art gentleman rig built faithfully from `Pasted image.png`.
Includes:
- Crisp 8-frame side-profile walk cycle
- Standing front & side idles
- Gorgeous C-curve reclining relaxed seated pose (modular puppet layers for smooth animation!)
- 6-frame sit-down transition with anticipation, forward lean, hip drop & cushion settle!
"""

import math
from palette import PixelCanvas, BAYER4, hex_rgb, rgba, add_pixel_outline

# Exact color palette extracted from Pasted image.png & harmonized with the Victorian study
CP = {
    'out':    hex_rgb('#140407'),

    # Skin (warm peach-terracotta matching Pasted image.png)
    'sk_dd':  hex_rgb('#8c4922'),
    'sk_d':   hex_rgb('#b86634'),
    'sk_m':   hex_rgb('#e08a4a'),
    'sk_l':   hex_rgb('#f0a664'),
    'sk_hi':  hex_rgb('#f9c484'),

    # Swept golden-honey sandy-blond hair
    'hr_dd':  hex_rgb('#523010'),
    'hr_d':   hex_rgb('#7d4d1c'),
    'hr_m':   hex_rgb('#a86c2a'),
    'hr_l':   hex_rgb('#cc9040'),
    'hr_hi':  hex_rgb('#e8b864'),

    # Thick dark-espresso/auburn drooping handlebar mustache
    'mu_dd':  hex_rgb('#2e1506'),
    'mu_d':   hex_rgb('#4a240b'),
    'mu_m':   hex_rgb('#693612'),
    'mu_l':   hex_rgb('#85481b'),

    # Deep wine-crimson velvet suit (#700018 exact hero tone!)
    'st_dd':  hex_rgb('#290209'),
    'st_d':   hex_rgb('#470410'),
    'st_m':   hex_rgb('#6e091b'),
    'st_l':   hex_rgb('#8f1429'),
    'st_ll':  hex_rgb('#b3283d'),
    'st_hi':  hex_rgb('#d44854'),

    # Darker shade for far/back arm & leg depth separation
    'bk_dd':  hex_rgb('#190206'),
    'bk_d':   hex_rgb('#30030b'),
    'bk_m':   hex_rgb('#4a0613'),
    'bk_l':   hex_rgb('#660d1d'),

    # Crisp ivory open-collar shirt
    'sh_d':   hex_rgb('#b0aca6'),
    'sh_m':   hex_rgb('#d8d4cc'),
    'sh_l':   hex_rgb('#f0ede6'),
    'sh_hi':  hex_rgb('#fffdf5'),

    # Cognac brown heeled oxford shoes
    'sho_dd': hex_rgb('#240e04'),
    'sho_d':  hex_rgb('#4d2109'),
    'sho_m':  hex_rgb('#7a3b14'),
    'sho_l':  hex_rgb('#a15320'),
    'sho_hi': hex_rgb('#c47438'),

    # Briarwood pipe & eyes
    'eye':    hex_rgb('#1e0e08'),
    'pipe_d': hex_rgb('#1a0f0a'),
    'pipe_m': hex_rgb('#472414'),
    'pipe_l': hex_rgb('#7a4326'),
    'emb':    hex_rgb('#ff9124'),
}


def draw_front_head(c: PixelCanvas, cx, cy, mouth=0, blink=False, brow_up=False, tilt_right=False):
    """
    Sculpted front/3/4 gentleman head matching Pasted image.png's T-pose head.
    Softer jaw/hairline, relaxed warm angle when seated toward the fireplace!
    """
    tx = 1 if tilt_right else 0
    # Solid neck angled softly into open shirt collar
    c.fill_poly([
        (cx - 2, cy + 6), (cx + 3, cy + 6),
        (cx + 3 - tx, cy + 12), (cx - 2 - tx, cy + 12)
    ], CP['sk_d'])
    c.fill_poly([
        (cx - 1, cy + 6), (cx + 3, cy + 6),
        (cx + 3 - tx, cy + 12), (cx - 1 - tx, cy + 12)
    ], CP['sk_m'])
    c.line(cx + 2, cy + 7, cx + 2 - tx, cy + 11, CP['sk_l'])
    c.rect(cx - 2, cy + 6, cx + 2, cy + 7, CP['sk_dd'])

    # Tucked ears
    c.rect(cx - 6, cy - 1, cx - 5, cy + 2, CP['sk_d'])
    c.rect(cx + 5, cy - 1, cx + 6, cy + 2, CP['sk_m'])

    # Softened sculpted face oval (matches Pasted image.png charm without boxy edges!)
    c.fill_poly([
        (cx - 4, cy - 5), (cx + 4, cy - 5), (cx + 5, cy - 2),
        (cx + 5, cy + 3), (cx + 3, cy + 6), (cx - 2, cy + 6),
        (cx - 4, cy + 3), (cx - 4, cy - 2)
    ], CP['sk_m'])
    c.line(cx - 4, cy - 4, cx - 4, cy + 3, CP['sk_d'])
    c.line(cx + 4, cy - 4, cx + 4, cy + 3, CP['sk_l'])
    c.px(cx + 3, cy - 1, CP['sk_hi'])
    c.px(cx + 4, cy - 1, CP['sk_hi'])
    c.rect(cx - 2, cy + 5, cx + 1, cy + 6, CP['sk_d'])
    c.px(cx + 2, cy + 5, CP['sk_l'])

    # Fuller rounded golden-honey swept hair (NO flat/boxy top!)
    hair_rows = [
        "....hhLLhh...",
        "..hhLLLLMMh..",
        ".hLLllMMlMMh.",
        ".hllMMhhhlMh.",
        ".hMMh.....hM.",
        ".hMh.......h.",
        ".hd..........",
    ]
    hcmap = {'h': CP['hr_dd'], 'd': CP['hr_d'], 'M': CP['hr_m'], 'l': CP['hr_l'], 'L': CP['hr_hi']}
    c.stamp_map(cx - 6, cy - 10, hair_rows, hcmap)
    c.rect(cx - 5, cy - 4, cx - 4, cy - 1, CP['hr_d'])
    c.rect(cx + 4, cy - 4, cx + 5, cy - 1, CP['hr_m'])

    # Expressive dark brows
    by = cy - 4 if brow_up else cy - 3
    c.rect(cx - 3, by, cx - 1, by + 1, CP['hr_dd'])
    c.rect(cx + 1, by, cx + 4, by + 1, CP['hr_d'])

    # Minimal dark pixel eyes (gaze shifted slightly toward fireplace if tilted)
    ex_off = 1 if tilt_right else 0
    if blink:
        c.rect(cx - 3, cy - 1, cx - 1, cy, CP['sk_dd'])
        c.rect(cx + 1, cy - 1, cx + 3, cy, CP['sk_dd'])
    else:
        c.rect(cx - 2 + ex_off, cy - 2, cx - 1 + ex_off, cy, CP['eye'])
        c.rect(cx + 2 + ex_off, cy - 2, cx + 3 + ex_off, cy, CP['eye'])

    # Sculpted nose bridge
    c.rect(cx, cy - 2, cx + 1, cy + 1, CP['sk_l'])
    c.px(cx, cy + 1, CP['sk_d'])
    c.px(cx + 1, cy + 1, CP['sk_hi'])

    # Thick drooping dark-espresso handlebar mustache
    mus_rows = [
        "..ddMMdd..",
        ".dMMmmMMd.",
        "dMMd..dMMd",
        "dd......dd",
    ]
    mcmap = {'d': CP['mu_dd'], 'm': CP['mu_m'], 'M': CP['mu_d']}
    c.stamp_map(cx - 5, cy + 2, mus_rows, mcmap)
    c.px(cx - 2, cy + 2, CP['mu_l'])
    c.px(cx + 2, cy + 2, CP['mu_l'])

    if mouth == 0:
        c.rect(cx - 1, cy + 4, cx + 2, cy + 5, CP['sk_d'])
    elif mouth == 1:
        c.rect(cx - 1, cy + 4, cx + 2, cy + 5, CP['out'])
        c.px(cx, cy + 5, hex_rgb('#a85046'))
    else:
        c.rect(cx - 2, cy + 4, cx + 2, cy + 6, CP['out'])
        c.rect(cx - 1, cy + 4, cx + 2, cy + 5, CP['sh_m'])
        c.rect(cx - 1, cy + 5, cx + 1, cy + 6, hex_rgb('#a8463e'))


def draw_side_head(c: PixelCanvas, cx, cy, mouth=0, blink=False):
    """Right-facing side-profile head faithfully matching char_side_ref.png!"""
    c.rect(cx - 3, cy + 5, cx + 3, cy + 10, CP['sk_d'])
    c.rect(cx - 2, cy + 5, cx + 3, cy + 10, CP['sk_m'])
    c.rect(cx + 1, cy + 5, cx + 3, cy + 9, CP['sk_l'])

    c.rect(cx - 5, cy - 8, cx + 4, cy + 5, CP['hr_m'])
    c.rect(cx - 1, cy - 6, cx + 5, cy + 6, CP['sk_m'])
    c.rect(cx + 2, cy - 5, cx + 5, cy + 5, CP['sk_l'])
    c.rect(cx + 5, cy - 1, cx + 7, cy + 1, CP['sk_l'])
    c.px(cx + 7, cy, CP['sk_hi'])
    c.px(cx + 5, cy + 1, CP['sk_d'])
    c.rect(cx - 1, cy + 5, cx + 5, cy + 6, CP['sk_d'])
    c.rect(cx + 2, cy + 4, cx + 5, cy + 5, CP['sk_l'])

    hair_rows = [
        "..hhLLLLhh..",
        ".hLLllllMMh.",
        "hLLllMMllMMh",
        "hllMMMMddMMh",
        "hMMMMdd..dd.",
        "hMMMdd......",
        ".hMMd.......",
        ".hMMd.......",
        "..hMd.......",
        "...hd.......",
    ]
    hcmap = {'h': CP['hr_dd'], 'd': CP['hr_d'], 'M': CP['hr_m'], 'l': CP['hr_l'], 'L': CP['hr_hi']}
    c.stamp_map(cx - 6, cy - 10, hair_rows, hcmap)
    c.rect(cx - 1, cy - 9, cx + 4, cy - 7, CP['hr_l'])
    c.line(cx - 2, cy - 9, cx + 3, cy - 9, CP['hr_hi'])
    c.rect(cx + 3, cy - 8, cx + 5, cy - 6, CP['hr_d'])
    c.rect(cx - 2, cy - 3, cx, cy + 3, CP['hr_d'])
    c.rect(cx - 2, cy - 1, cx + 1, cy + 2, CP['sk_d'])
    c.px(cx - 1, cy, CP['sk_m'])
    c.px(cx, cy + 1, CP['sk_m'])

    c.rect(cx + 2, cy - 3, cx + 5, cy - 2, CP['hr_dd'])
    if blink:
        c.rect(cx + 3, cy - 1, cx + 5, cy, CP['sk_dd'])
    else:
        c.px(cx + 3, cy - 2, CP['eye'])
        c.px(cx + 3, cy - 1, CP['eye'])

    c.rect(cx + 2, cy + 2, cx + 7, cy + 3, CP['mu_d'])
    c.rect(cx + 1, cy + 3, cx + 6, cy + 4, CP['mu_dd'])
    c.px(cx + 3, cy + 2, CP['mu_l'])
    c.px(cx + 6, cy + 2, CP['mu_m'])
    if mouth == 1:
        c.rect(cx + 3, cy + 4, cx + 5, cy + 5, CP['out'])
    elif mouth == 2:
        c.rect(cx + 3, cy + 4, cx + 6, cy + 6, CP['out'])


def _curved_limb(c: PixelCanvas, pts, widths, col_dd, col_m, col_l=None, col_hi=None):
    """Smooth tapered multi-segment pixel-art curved limb (zero rigid ruler tubes!)."""
    # Build smooth quadratic/catmull samples along pts
    segs = []
    if len(pts) == 3:
        p0, p1, p2 = pts
        w0, w1, w2 = widths
        for i in range(25):
            t = i / 24.0
            mt = 1.0 - t
            x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            w = mt * mt * w0 + 2 * mt * t * w1 + t * t * w2
            segs.append((x, y, w))
    else:
        for i in range(len(pts) - 1):
            p0, p1 = pts[i], pts[i + 1]
            w0, w1 = widths[i], widths[i + 1]
            for j in range(13):
                t = j / 12.0
                segs.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, w0 + (w1 - w0) * t))

    # Paint shaded tapered disks along curve with lighting perpendicular to curve tangent
    for i, (x, y, w) in enumerate(segs):
        r = max(1.0, w * 0.5)
        tx = segs[min(len(segs) - 1, i + 1)][0] - segs[max(0, i - 1)][0]
        ty = segs[min(len(segs) - 1, i + 1)][1] - segs[max(0, i - 1)][1]
        ln = max(0.001, math.hypot(tx, ty))
        nx, ny = -ty / ln, tx / ln
        # Ensure normal points generally upper-right (toward fireplace light!)
        if nx * 0.45 - ny * 0.85 < 0:
            nx, ny = -nx, -ny
        c.fill_ellipse(x, y, r, r, col_m)
        c.fill_ellipse(x - nx * r * 0.34, y - ny * r * 0.34, r * 0.58, r * 0.58, col_dd)
        if col_l is not None:
            c.fill_ellipse(x + nx * r * 0.28, y + ny * r * 0.28, r * 0.52, r * 0.52, col_l)
        if col_hi is not None and i > 1 and i < len(segs) - 1:
            c.px(round(x + nx * r * 0.72), round(y + ny * r * 0.72), col_hi)


def _draw_side_shoe(c: PixelCanvas, ax, ay, angle_rad=0.0, dark=False):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    def rot(px, py): return (ax + px * ca - py * sa, ay + px * sa + py * ca)
    # Sculpted curved heeled cognac oxford shoe (NOT a flat brick!)
    pts = [rot(-4, 0), rot(1, -1), rot(6, 1), rot(11, 3), rot(10, 5), rot(2, 5), rot(0, 4), rot(-4, 5)]
    c.fill_poly(pts, CP['sho_d'] if dark else CP['sho_m'])
    c.line(round(rot(0, 0)[0]), round(rot(0, 0)[1]), round(rot(9, 2)[0]), round(rot(9, 2)[1]),
           CP['sho_m'] if dark else CP['sho_hi'])
    c.line(round(rot(-4, 5)[0]), round(rot(-4, 5)[1]), round(rot(10, 5)[0]), round(rot(10, 5)[1]),
           CP['sho_dd'])
    c.px(round(rot(7, 2)[0]), round(rot(7, 2)[1]), CP['sho_hi'] if not dark else CP['sho_l'])


def _draw_relaxed_oxford_34(c: PixelCanvas, ax, ay, dangling=False):
    """Sculpted 3/4 cognac leather oxford shoe with rounded toe, heel & warm firelight sheen!"""
    if dangling:
        # Elegant angled toe-down dangling oxford on crossed leg
        pts = [
            (ax - 2, ay - 2), (ax + 4, ay - 4), (ax + 9, ay + 2),
            (ax + 10, ay + 6), (ax + 5, ay + 7), (ax + 1, ay + 4), (ax - 3, ay + 2)
        ]
        c.fill_poly(pts, CP['sho_m'])
        c.line(ax + 3, ay - 3, ax + 9, ay + 2, CP['sho_hi'])
        c.line(ax + 4, ay - 1, ax + 8, ay + 3, CP['sho_l'])
        c.line(ax - 2, ay + 2, ax + 6, ay + 7, CP['sho_dd'])
        c.px(ax + 7, ay + 2, CP['sho_hi'])
    else:
        # Grounded planted oxford resting solidly on the Persian rug edge!
        pts = [
            (ax - 4, ay - 1), (ax + 3, ay - 1), (ax + 11, ay + 2),
            (ax + 12, ay + 4), (ax + 3, ay + 5), (ax - 4, ay + 5)
        ]
        c.fill_poly(pts, CP['sho_m'])
        c.line(ax + 1, ay - 1, ax + 10, ay + 2, CP['sho_hi'])
        c.line(ax + 2, ay, ax + 9, ay + 2, CP['sho_l'])
        c.rect(ax - 4, ay + 4, ax + 12, ay + 5, CP['sho_dd'])
        # Slight heel notch
        c.px(ax + 2, ay + 4, CP['sho_d'])


def _build_seated_layers():
    """
    Disney-quality C-curve reclining relaxed gentleman seated deep inside the wingback armchair!
    All layers share tight canvas (96x118) anchored at room (60, 140) so every joint aligns perfectly!
    """
    OX, OY = 60, 140
    SW, SH = 96, 118
    def lx(rx): return rx - OX
    def ly(ry): return ry - OY

    # ---- Layer 1: Deep Ambient Occlusion Contact Shadow ----
    shadow = PixelCanvas(SW, SH)
    shadow.fill_ellipse(lx(91), ly(207), 24.0, 9.0, rgba(14, 3, 6, 155))   # hips sunk into cushion
    shadow.fill_ellipse(lx(86), ly(185), 18.0, 18.0, rgba(14, 3, 6, 115))  # back resting into velvet
    shadow.fill_ellipse(lx(117), ly(250), 11.0, 3.0, rgba(12, 5, 4, 165))  # planted shoe shadow
    shadow.fill_ellipse(lx(129), ly(189), 8.0, 3.5, rgba(14, 3, 6, 125))   # forearm resting on scroll

    # ---- Layer 2: Back/Supporting Leg + Planted 3/4 Oxford Shoe ----
    leg_back = PixelCanvas(SW, SH)
    # Thigh tucked smoothly forward from deep-seated hip (85, 207) -> rounded knee (112, 209)
    _curved_limb(leg_back,
                 [(lx(82), ly(207)), (lx(98), ly(208)), (lx(113), ly(210))],
                 [13, 12, 10.5], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    # Tapered calf dropping organically down to ankle (113, 245)
    _curved_limb(leg_back,
                 [(lx(112), ly(209)), (lx(113), ly(228)), (lx(113), ly(244))],
                 [10.2, 8.2, 6.8], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    # Dark sock peek & grounded 3/4 oxford resting squarely on rug at y=250
    leg_back.rect(lx(110), ly(243), lx(116), ly(246), CP['out'])
    _draw_relaxed_oxford_34(leg_back, lx(112), ly(245), dangling=False)
    add_pixel_outline(leg_back, CP['out'], diagonal=False)

    # ---- Layer 3: Crossed Foreground Leg (organic thigh -> knee -> tapered calf -> dangling shoe!) ----
    leg_cross = PixelCanvas(SW, SH)
    # Sweeping relaxed thigh draped diagonally OVER the supporting leg (ZERO straight ruler!)
    _curved_limb(leg_cross,
                 [(lx(77), ly(205)), (lx(97), ly(200)), (lx(115), ly(202))],
                 [13.5, 12.8, 10.8], CP['st_d'], CP['st_m'], CP['st_ll'], CP['st_hi'])
    # Softly curved crossed shin descending diagonally to ankle (138, 224)
    _curved_limb(leg_cross,
                 [(lx(114), ly(202)), (lx(126), ly(212)), (lx(137), ly(224))],
                 [10.4, 8.4, 6.6], CP['st_d'], CP['st_l'], CP['st_ll'], CP['st_hi'])
    # Dark sock peek & elegant dangling angled oxford!
    leg_cross.fill_poly([(lx(134), ly(223)), (lx(139), ly(220)), (lx(141), ly(224)), (lx(136), ly(227))], CP['out'])
    _draw_relaxed_oxford_34(leg_cross, lx(138), ly(226), dangling=True)
    # Soft velvet knee crease fold
    leg_cross.line(lx(109), ly(200), lx(115), ly(201), CP['st_hi'])
    leg_cross.line(lx(114), ly(207), lx(118), ly(203), CP['st_dd'])
    add_pixel_outline(leg_cross, CP['out'], diagonal=False)

    # ---- Layer 4: Reclining C-Curve Velvet Torso (sunk cozily back into the wingback cushion!) ----
    torso = PixelCanvas(SW, SH)
    # Notice natural relaxed recline: shoulders sit at x=75..106 (slightly left!), sloped softly!
    # Jacket hips drape smoothly down OVER top of thigh (y=206..209) — NO flat floating cutoff!
    body_poly = [
        (lx(73), ly(178)), (lx(82), ly(169)), (lx(98), ly(169)), (lx(107), ly(175)),
        (lx(107), ly(194)), (lx(101), ly(206)), (lx(79), ly(209)), (lx(72), ly(196))
    ]
    torso.fill_poly(body_poly, CP['st_m'])
    # Smooth volumetric velvet shading (cool shadow into chair back on left, warm firelight on right!)
    for y in range(ly(169), ly(210)):
        for x in range(lx(71), lx(109)):
            if torso.get(x, y)[3] == 0:
                continue
            nx = (x - lx(90)) / 18.0
            ny = (y - ly(189)) / 20.0
            lum = 0.44 + nx * 0.42 - ny * 0.14
            b = BAYER4[y & 3, x & 3]
            if lum < 0.20 + b * 0.06: col = CP['st_dd']
            elif lum < 0.38 + b * 0.06: col = CP['st_d']
            elif lum < 0.60 + b * 0.06: col = CP['st_m']
            elif lum < 0.78 + b * 0.06: col = CP['st_l']
            else: col = CP['st_ll']
            torso.px(x, y, col)

    # Draped curved lower jacket skirt overlapping lap/hip naturally
    torso.fill_poly([(lx(74), ly(200)), (lx(87), ly(202)), (lx(84), ly(210)), (lx(72), ly(207))], CP['st_d'])
    torso.line(lx(74), ly(200), lx(86), ly(202), CP['st_m'])

    # Crisp clean ivory open-collar shirt reclining naturally along chest curve
    shirt_poly = [
        (lx(86), ly(169)), (lx(96), ly(169)),
        (lx(95), ly(195)), (lx(89), ly(198)), (lx(86), ly(182))
    ]
    torso.fill_poly(shirt_poly, CP['sh_l'])
    torso.fill_poly([(lx(91), ly(169)), (lx(96), ly(169)), (lx(95), ly(195)), (lx(91), ly(196))], CP['sh_hi'])
    torso.line(lx(86), ly(170), lx(89), ly(197), CP['sh_m'])
    # Relaxed open shirt collar wings peeking gracefully at neck!
    torso.fill_poly([(lx(84), ly(168)), (lx(89), ly(170)), (lx(86), ly(174))], CP['sh_hi'])
    torso.fill_poly([(lx(98), ly(168)), (lx(93), ly(170)), (lx(96), ly(174))], CP['sh_hi'])

    # Sculpted curved velvet lapels tapering seamlessly down the chest
    torso.fill_poly([(lx(83), ly(169)), (lx(87), ly(171)), (lx(90), ly(197)), (lx(82), ly(183))], CP['st_l'])
    torso.line(lx(84), ly(170), lx(88), ly(193), CP['st_ll'])
    torso.fill_poly([(lx(95), ly(171)), (lx(99), ly(169)), (lx(101), ly(184)), (lx(94), ly(197))], CP['st_ll'])
    torso.line(lx(98), ly(170), lx(99), ly(184), CP['st_hi'])

    # Crisp folded white pocket square peeking softly on chest
    torso.fill_poly([(lx(100), ly(181)), (lx(104), ly(180)), (lx(104), ly(183)), (lx(100), ly(183))], CP['sh_l'])
    torso.line(lx(100), ly(183), lx(104), ly(183), CP['sh_d'])
    add_pixel_outline(torso, CP['out'], diagonal=False)

    # ---- Layer 5: Viewer-Left Arm (curved relaxed resting against ribs holding briarwood pipe!) ----
    arm_pipe = PixelCanvas(SW, SH)
    _curved_limb(arm_pipe,
                 [(lx(75), ly(176)), (lx(69), ly(193)), (lx(76), ly(198))],
                 [9.5, 8.2, 7.6], CP['st_dd'], CP['st_d'], CP['st_m'])
    _curved_limb(arm_pipe,
                 [(lx(75), ly(197)), (lx(83), ly(194)), (lx(91), ly(189))],
                 [7.8, 7.2, 6.2], CP['st_d'], CP['st_m'], CP['st_ll'])
    # White shirt cuff + expressive hand gently cradling pipe stem
    arm_pipe.fill_poly([(lx(88), ly(187)), (lx(91), ly(186)), (lx(92), ly(192)), (lx(89), ly(193))], CP['sh_l'])
    arm_pipe.fill_ellipse(lx(92), ly(189), 3.2, 2.8, CP['sk_m'])
    arm_pipe.px(lx(91), ly(187), CP['sk_l'])
    arm_pipe.px(lx(93), ly(187), CP['sk_hi'])
    # Curved classic briarwood tobacco pipe
    pbx, pby = 99, 181
    arm_pipe.line(lx(92), ly(187), lx(pbx - 1), ly(pby + 2), CP['pipe_d'])
    arm_pipe.line(lx(91), ly(182), lx(93), ly(186), CP['pipe_d'])
    arm_pipe.rect(lx(pbx - 2), ly(pby - 2), lx(pbx + 3), ly(pby + 3), CP['pipe_m'])
    arm_pipe.rect(lx(pbx - 1), ly(pby - 2), lx(pbx + 2), ly(pby + 1), CP['pipe_l'])
    arm_pipe.px(lx(pbx), ly(pby - 2), CP['emb'])
    arm_pipe.px(lx(pbx + 1), ly(pby - 2), hex_rgb('#ffcf75'))
    add_pixel_outline(arm_pipe, CP['out'], diagonal=False)

    # ---- Layer 6: Viewer-Right Arm (curved naturally OVER rounded scroll armrest, relaxed draped hand!) ----
    arm_rest = PixelCanvas(SW, SH)
    _curved_limb(arm_rest,
                 [(lx(103), ly(175)), (lx(114), ly(184)), (lx(127), ly(187))],
                 [9.5, 8.2, 6.8], CP['st_d'], CP['st_l'], CP['st_ll'], CP['st_hi'])
    # Crisp white cuff hugging wrist
    arm_rest.fill_poly([(lx(124), ly(185)), (lx(127), ly(185)), (lx(128), ly(190)), (lx(125), ly(190))], CP['sh_hi'])
    # Relaxed wrist & softly curled draped fingers over the front scroll curve!
    arm_rest.fill_poly([
        (lx(127), ly(186)), (lx(134), ly(187)), (lx(136), ly(192)),
        (lx(134), ly(196)), (lx(131), ly(195)), (lx(129), ly(191)), (lx(126), ly(190))
    ], CP['sk_m'])
    arm_rest.line(lx(128), ly(186), lx(134), ly(188), CP['sk_hi'])
    arm_rest.px(lx(135), ly(191), CP['sk_l'])
    arm_rest.px(lx(133), ly(194), CP['sk_d'])
    arm_rest.px(lx(131), ly(193), CP['sk_d'])
    add_pixel_outline(arm_rest, CP['out'], diagonal=False)

    # ---- Layer 7: Gesturing Open Hand Variant (for talking emphasis!) ----
    arm_gesture = PixelCanvas(SW, SH)
    _curved_limb(arm_gesture,
                 [(lx(103), ly(175)), (lx(115), ly(184)), (lx(126), ly(181))],
                 [9.5, 8.2, 6.8], CP['st_d'], CP['st_l'], CP['st_ll'], CP['st_hi'])
    arm_gesture.fill_poly([(lx(124), ly(179)), (lx(127), ly(178)), (lx(128), ly(184)), (lx(125), ly(184))], CP['sh_hi'])
    arm_gesture.fill_poly([
        (lx(127), ly(180)), (lx(133), ly(176)), (lx(135), ly(179)),
        (lx(133), ly(183)), (lx(128), ly(184))
    ], CP['sk_m'])
    arm_gesture.line(lx(128), ly(179), lx(133), ly(176), CP['sk_hi'])
    arm_gesture.px(lx(134), ly(177), CP['sk_hi'])
    add_pixel_outline(arm_gesture, CP['out'], diagonal=False)

    # ---- Layer 8: Sculpted Head Variants (clean swap states for talking/blinking/brows!) ----
    def make_head_layer(mouth=0, blink=False, brow_up=False):
        hc = PixelCanvas(SW, SH)
        draw_front_head(hc, lx(91), ly(159), mouth=mouth, blink=blink, brow_up=brow_up, tilt_right=True)
        add_pixel_outline(hc, CP['out'], diagonal=False)
        return hc

    heads = {
        'idle': make_head_layer(0, False, False),
        'blink': make_head_layer(0, True, False),
        'talk1': make_head_layer(1, False, False),
        'talk2': make_head_layer(2, False, True),
    }

    # Composite full relaxed seated pose for static PNG export & sit_transition Frame 5!
    sitting_full = PixelCanvas(SW, SH)
    sitting_full.alpha_composite(leg_back)
    sitting_full.alpha_composite(torso)
    sitting_full.alpha_composite(leg_cross)
    sitting_full.alpha_composite(arm_rest)
    sitting_full.alpha_composite(arm_pipe)
    sitting_full.alpha_composite(heads['idle'])

    return {
        'shadow': shadow,
        'leg_back': leg_back,
        'torso': torso,
        'leg_cross': leg_cross,
        'arm_pipe': arm_pipe,
        'arm_rest': arm_rest,
        'arm_gesture': arm_gesture,
        'head_idle': heads['idle'],
        'head_blink': heads['blink'],
        'head_talk1': heads['talk1'],
        'head_talk2': heads['talk2'],
        'sitting_full': sitting_full,
    }


def draw_walk_frame(phase_idx, total_frames=8):
    """Crisp side-profile walk-cycle frame matching Pasted image.png (48x114, feet at y=108)."""
    W_F, H_F = 48, 114
    c = PixelCanvas(W_F, H_F)
    cx = 23

    ph = (phase_idx / float(total_frames)) * math.pi * 2.0
    bob = round(-abs(math.sin(ph)) * 2.0)
    hip_x, hip_y = cx, 60 + bob
    sho_x, sho_y = cx + 1, 31 + bob

    def leg_joints(angle_offset):
        a = ph + angle_offset
        hip_ang = math.sin(a) * 0.42
        swing_lift = max(0.0, math.cos(a - 0.5))
        knee_bend = 0.06 + swing_lift * 0.58
        kx = hip_x + math.sin(hip_ang) * 23.5
        ky = hip_y + math.cos(hip_ang) * 23.5
        shin_ang = hip_ang - knee_bend
        ax = kx + math.sin(shin_ang) * 22.5
        ay = min(104.5, ky + math.cos(shin_ang) * 22.5)
        foot_tilt = -max(0.0, -math.sin(a)) * 0.22 + max(0.0, math.sin(a)) * 0.14
        return (kx, ky), (ax, ay), foot_tilt

    def arm_joints(angle_offset):
        a = ph + angle_offset
        u_ang = -math.sin(a) * 0.34
        bend = 0.14 + max(0.0, -math.sin(a)) * 0.24
        ex = sho_x + math.sin(u_ang) * 15.5
        ey = sho_y + math.cos(u_ang) * 15.5
        hx = ex + math.sin(u_ang + bend) * 13.5
        hy = ey + math.cos(u_ang + bend) * 13.5
        return (ex, ey), (hx, hy)

    # Far arm & far leg
    eb, hb = arm_joints(math.pi)
    _curved_limb(c, [(sho_x + 1, sho_y + 2), eb, hb], [6.2, 5.4, 4.6], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    c.fill_ellipse(hb[0], hb[1] + 2, 2.5, 3.0, CP['sk_d'])

    kb, ab, fb = leg_joints(math.pi)
    _curved_limb(c, [(hip_x, hip_y), kb, ab], [7.8, 6.4, 5.2], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    _draw_side_shoe(c, ab[0], ab[1] + 1, fb, dark=True)

    # Near leg
    kf, af, ff = leg_joints(0.0)
    _curved_limb(c, [(hip_x, hip_y), kf, af], [8.2, 6.8, 5.6], CP['st_dd'], CP['st_m'], CP['st_ll'])
    _draw_side_shoe(c, af[0], af[1] + 1, ff, dark=False)

    # Tailored velvet torso + flared coat tail + sloped white collar
    tail_flare = 2.0 + abs(math.sin(ph)) * 1.6
    torso = [
        (sho_x - 6, sho_y - 1), (sho_x + 5, sho_y - 1),
        (hip_x + 5, hip_y + 6), (hip_x - 6 - tail_flare, hip_y + 7),
        (hip_x - 6, hip_y - 5)
    ]
    c.fill_poly(torso, CP['st_m'])
    c.line(sho_x - 6, sho_y - 1, hip_x - 6 - tail_flare, hip_y + 7, CP['st_dd'])
    c.line(sho_x + 5, sho_y - 1, hip_x + 5, hip_y + 5, CP['st_ll'])
    c.fill_poly([(sho_x - 4, sho_y - 3), (sho_x + 1, sho_y - 3), (sho_x + 6, sho_y + 6), (sho_x + 4, sho_y + 6)], CP['sh_l'])
    c.line(sho_x + 1, sho_y - 3, sho_x + 6, sho_y + 6, CP['sh_hi'])
    c.rect(sho_x + 4, sho_y + 6, sho_x + 6, sho_y + 15, CP['sh_hi'])

    draw_side_head(c, sho_x + 1, sho_y - 10, mouth=0, blink=False)

    ef, hf = arm_joints(0.0)
    _curved_limb(c, [(sho_x, sho_y + 2), ef, hf], [7.2, 6.0, 5.0], CP['st_d'], CP['st_m'], CP['st_ll'])
    c.fill_ellipse(hf[0], hf[1], 2.5, 2.0, CP['sh_hi'])
    c.fill_ellipse(hf[0] + 0.5, hf[1] + 3, 2.8, 3.2, CP['sk_m'])
    c.px(round(hf[0] + 2), round(hf[1] + 2), CP['sk_l'])

    add_pixel_outline(c, CP['out'], diagonal=False)
    return c


def draw_standing_front():
    """Refined standing front idle matching Pasted image.png!"""
    W_S, H_S = 52, 114
    c = PixelCanvas(W_S, H_S)
    cx = 26

    for lx0, lx1, dark in ((cx - 8, cx - 1, False), (cx + 1, cx + 8, True)):
        col_d = CP['st_d'] if not dark else CP['st_dd']
        col_l = CP['st_ll'] if not dark else CP['st_l']
        c.rect(lx0, 62, lx1, 105, CP['st_m'])
        c.rect(lx0, 62, lx0 + 2, 105, col_d)
        c.rect(lx1 - 2, 62, lx1, 105, col_l)
        c.rect(lx0 - 1, 102, lx1 + 1, 106, CP['st_m'])

    _draw_relaxed_oxford_34(c, cx - 6, 105, dangling=False)
    _draw_relaxed_oxford_34(c, cx + 3, 105, dangling=False)

    _curved_limb(c, [(cx - 11, 32), (cx - 13, 46), (cx - 14, 61)], [7.2, 6.0, 5.2], CP['st_dd'], CP['st_d'], CP['st_m'])
    c.rect(cx - 16, 59, cx - 11, 62, CP['sh_l'])
    c.fill_ellipse(cx - 14, 65, 2.7, 3.4, CP['sk_d'])
    _curved_limb(c, [(cx + 11, 32), (cx + 13, 46), (cx + 14, 61)], [7.2, 6.0, 5.2], CP['st_m'], CP['st_l'], CP['st_hi'])
    c.rect(cx + 11, 59, cx + 16, 62, CP['sh_hi'])
    c.fill_ellipse(cx + 14, 65, 2.7, 3.4, CP['sk_m'])
    c.px(cx + 15, 64, CP['sk_l'])

    torso = [
        (cx - 12, 31), (cx - 7, 27), (cx + 7, 27), (cx + 12, 31),
        (cx + 9, 49), (cx + 11, 66), (cx - 11, 66), (cx - 9, 49)
    ]
    c.fill_poly(torso, CP['st_m'])
    c.fill_poly([(cx - 12, 31), (cx - 8, 28), (cx - 7, 66), (cx - 11, 66)], CP['st_d'])
    c.fill_poly([(cx + 8, 28), (cx + 12, 31), (cx + 11, 66), (cx + 7, 66)], CP['st_l'])
    c.line(cx, 54, cx, 66, CP['st_dd'])

    c.fill_poly([(cx - 5, 27), (cx + 5, 27), (cx + 2, 50), (cx - 2, 50)], CP['sh_l'])
    c.rect(cx - 2, 27, cx + 2, 50, CP['sh_hi'])
    c.line(cx - 4, 27, cx - 2, 49, CP['sh_m'])
    c.fill_poly([(cx - 6, 26), (cx - 2, 27), (cx - 5, 31)], CP['sh_hi'])
    c.fill_poly([(cx + 6, 26), (cx + 2, 27), (cx + 5, 31)], CP['sh_hi'])
    c.fill_poly([(cx - 7, 27), (cx - 4, 27), (cx - 1, 52), (cx - 8, 40)], CP['st_l'])
    c.fill_poly([(cx + 4, 27), (cx + 7, 27), (cx + 8, 40), (cx + 1, 52)], CP['st_ll'])
    c.line(cx + 5, 28, cx + 6, 41, CP['st_hi'])

    draw_front_head(c, cx, 18, mouth=0, blink=False)
    add_pixel_outline(c, CP['out'], diagonal=False)
    return c


def draw_sit_transition_frame(step_idx, seated_final):
    """
    Disney 6-frame Pivot + Sit-Down sequence with ANTICIPATION, FORWARD LEAN,
    C-CURVE DESCENT, CUSHION SQUASH, and SMOOTH LEG CROSS into `seated_final`!
    """
    OX, OY = 60, 140
    SW, SH = 96, 118
    c = PixelCanvas(SW, SH)
    def lx(rx): return rx - OX
    def ly(ry): return ry - OY

    if step_idx == 0:
        # Arrive side-profile in front of chair
        c.alpha_composite(draw_walk_frame(0, 8), lx(74), ly(142))
        return c

    if step_idx == 1:
        # Pivot to 3/4 view — subtle anticipation before sitting!
        c.alpha_composite(draw_standing_front(), lx(66), ly(143))
        return c

    if step_idx == 5:
        # Pixel-identical handoff into our gorgeous live Disney relaxed seated puppet!
        return seated_final

    # Frames 2 (anticipate/bend forward), 3 (mid descent reaching for armrest), 4 (cushion SQUASH + both feet planted!)
    poses = {
        2: dict(hip_x=90, hip_y=194, sho_x=94, sho_y=167, knee_l=101, knee_r=111, ky=216, fy=246, cross=0.0),
        3: dict(hip_x=88, hip_y=201, sho_x=92, sho_y=171, knee_l=103, knee_r=113, ky=212, fy=246, cross=0.0),
        4: dict(hip_x=86, hip_y=208, sho_x=89, sho_y=173, knee_l=106, knee_r=113, ky=210, fy=246, cross=0.35),
    }
    p = poses[step_idx]

    # Far leg planted
    _curved_limb(c, [(lx(p['hip_x'] + 2), ly(p['hip_y'])), (lx(p['knee_r']), ly(p['ky'])), (lx(113), ly(244))],
                 [11.5, 9.8, 7.2], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    _draw_relaxed_oxford_34(c, lx(112), ly(245), dangling=False)

    # Near leg planted (2, 3) or lifting to cross (4)
    if p['cross'] < 0.1:
        _curved_limb(c, [(lx(p['hip_x'] - 4), ly(p['hip_y'] + 1)), (lx(p['knee_l']), ly(p['ky'] + 1)), (lx(103), ly(244))],
                     [12, 10.2, 7.4], CP['st_d'], CP['st_m'], CP['st_ll'])
        _draw_relaxed_oxford_34(c, lx(101), ly(245), dangling=False)
    else:
        _curved_limb(c, [(lx(p['hip_x'] - 5), ly(p['hip_y'] - 1)), (lx(109), ly(203)), (lx(127), ly(229))],
                     [12.5, 10.6, 6.8], CP['st_d'], CP['st_l'], CP['st_ll'])
        _draw_relaxed_oxford_34(c, lx(127), ly(231), dangling=True)

    # Rounded reclining torso leaning forward on descent (2, 3) then settling back (4)!
    sx, sy, hx, hy = p['sho_x'], p['sho_y'], p['hip_x'], p['hip_y']
    body = [
        (lx(sx - 15), ly(sy + 6)), (lx(sx - 6), ly(sy - 2)),
        (lx(sx + 9), ly(sy - 2)), (lx(sx + 16), ly(sy + 5)),
        (lx(hx + 14), ly(hy + 2)), (lx(hx - 14), ly(hy + 3))
    ]
    c.fill_poly(body, CP['st_m'])
    c.fill_poly([(lx(sx - 15), ly(sy + 6)), (lx(sx - 7), ly(sy)), (lx(hx - 7), ly(hy + 2)), (lx(hx - 14), ly(hy + 3))], CP['st_d'])
    c.fill_poly([(lx(sx - 4), ly(sy - 2)), (lx(sx + 6), ly(sy - 2)), (lx(hx + 4), ly(hy - 8)), (lx(hx - 2), ly(hy - 8))], CP['sh_l'])
    c.fill_poly([(lx(sx - 7), ly(sy - 1)), (lx(sx - 3), ly(sy)), (lx(hx - 2), ly(hy - 6)), (lx(sx - 8), ly(sy + 14))], CP['st_l'])
    c.fill_poly([(lx(sx + 5), ly(sy)), (lx(sx + 9), ly(sy - 1)), (lx(sx + 11), ly(sy + 14)), (lx(hx + 3), ly(hy - 6))], CP['st_ll'])

    # Curved arms reaching for armrest & cradling pipe
    _curved_limb(c, [(lx(sx - 13), ly(sy + 5)), (lx(sx - 20), ly(sy + 21)), (lx(sx - 3), ly(sy + 18))],
                 [8.2, 7.2, 6.2], CP['st_dd'], CP['st_d'], CP['st_m'])
    c.fill_ellipse(lx(sx - 2), ly(sy + 18), 3.0, 2.6, CP['sk_m'])

    _curved_limb(c, [(lx(sx + 13), ly(sy + 5)), (lx(118), ly(sy + 14)), (lx(127), ly(187))],
                 [8.2, 7.2, 6.2], CP['st_d'], CP['st_l'], CP['st_hi'])
    c.fill_ellipse(lx(129), ly(189), 3.2, 2.8, CP['sk_m'])

    draw_front_head(c, lx(sx + 1), ly(sy - 11), mouth=0, blink=(step_idx == 4), tilt_right=True)
    add_pixel_outline(c, CP['out'], diagonal=False)
    return c


def build_sprite_sheets():
    seated = _build_seated_layers()
    walk_frames = [draw_walk_frame(i, 8) for i in range(8)]
    walk_sheet = PixelCanvas(48 * 8, 114)
    for i, wf in enumerate(walk_frames):
        walk_sheet.alpha_composite(wf, i * 48, 0)

    sit_frames = [draw_sit_transition_frame(i, seated['sitting_full']) for i in range(6)]
    sit_sheet = PixelCanvas(96 * 6, 118)
    for i, sf in enumerate(sit_frames):
        sit_sheet.alpha_composite(sf, i * 96, 0)

    stand_front = draw_standing_front()
    side_idle = draw_walk_frame(0, 8)

    anchor = {
        'room_x': 60,
        'room_y': 140,
        'width': 96,
        'height': 118,
        'pipe_tip_room_x': 99,
        'pipe_tip_room_y': 179,
        'seat_center_room_x': 91,
        'seat_center_room_y': 206,
        'planted_foot_room_x': 117,
        'planted_foot_room_y': 250,
    }
    return {
        'walk_sheet': walk_sheet,
        'sit_sheet': sit_sheet,
        'stand_front': stand_front,
        'side_idle': side_idle,
        'sitting': seated['sitting_full'],
        'shadow': seated['shadow'],
        'seated_layers': seated,
        'anchor': anchor,
    }
