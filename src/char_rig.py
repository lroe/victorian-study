"""
Studio-grade Disney-principle pixel-art gentleman rig built from `Pasted image.png`.
NO cigar / NO pipe. Larger sculpted head with rich wavy golden-honey hair.
Butter-smooth curved arms, legs, tailored velvet torso, sculpted hands & cognac oxfords.
Exports:
- 8-frame Disney walk cycle (Contact -> Down -> Passing -> Up with squash/stretch & coat tail!)
- 6-frame sit-down transition (Anticipation -> Pivot -> Forward Lean -> Cushion Squash -> Lift -> Settle)
- Modular high-detail seated puppet layers for overlapping-action talking & gesturing!
"""

import math
from palette import PixelCanvas, BAYER4, hex_rgb, rgba, add_pixel_outline

CP = {
    'out':    hex_rgb('#140407'),

    # Warm peach-terracotta skin (matches Pasted image.png)
    'sk_dd':  hex_rgb('#8a4620'),
    'sk_d':   hex_rgb('#b86432'),
    'sk_m':   hex_rgb('#de8a4b'),
    'sk_l':   hex_rgb('#f0a868'),
    'sk_hi':  hex_rgb('#fad096'),

    # Rich golden-honey wavy hair (extra volume & crisp strand clusters!)
    'hr_dd':  hex_rgb('#4d2c0e'),
    'hr_d':   hex_rgb('#7a4b1b'),
    'hr_m':   hex_rgb('#a86e2a'),
    'hr_l':   hex_rgb('#cc9342'),
    'hr_hi':  hex_rgb('#ebd07c'),
    'hr_sp':  hex_rgb('#f7e4a6'),

    # Thick dark-espresso drooping handlebar mustache
    'mu_dd':  hex_rgb('#2b1305'),
    'mu_d':   hex_rgb('#47220a'),
    'mu_m':   hex_rgb('#693512'),
    'mu_l':   hex_rgb('#8c4b1b'),

    # Rich wine-crimson velvet suit (#700018 exact hero tone!)
    'st_dd':  hex_rgb('#260208'),
    'st_d':   hex_rgb('#470410'),
    'st_m':   hex_rgb('#6e091b'),
    'st_l':   hex_rgb('#91142a'),
    'st_ll':  hex_rgb('#b52a3f'),
    'st_hi':  hex_rgb('#d94e5a'),

    # Far/back limb depth-separation velvet ramp
    'bk_dd':  hex_rgb('#180205'),
    'bk_d':   hex_rgb('#2f030a'),
    'bk_m':   hex_rgb('#4c0613'),
    'bk_l':   hex_rgb('#660e1f'),

    # Crisp ivory open-collar shirt
    'sh_d':   hex_rgb('#aba59f'),
    'sh_m':   hex_rgb('#d6d1c8'),
    'sh_l':   hex_rgb('#efebe2'),
    'sh_hi':  hex_rgb('#fffcf4'),

    # Cognac heeled leather oxford shoes
    'sho_dd': hex_rgb('#220d03'),
    'sho_d':  hex_rgb('#4a1f08'),
    'sho_m':  hex_rgb('#7a3b14'),
    'sho_l':  hex_rgb('#a65622'),
    'sho_hi': hex_rgb('#cc7b3d'),

    'eye':    hex_rgb('#1a0c06'),
    'lip':    hex_rgb('#a84d42'),
    'tongue': hex_rgb('#b54d45'),
}


def draw_front_head(c: PixelCanvas, cx, cy, mouth=0, blink=False, brow_up=False, look_right=False):
    """
    Slightly LARGER sculpted front/3/4 gentleman head (~17x24px total with full wavy hair!).
    Unmistakable likeness to Pasted image.png with museum-grade pixel volume & warmth.
    """
    tx = 1 if look_right else 0

    # Solid muscular neck tapering gently into open shirt collar
    c.fill_poly([
        (cx - 3, cy + 7), (cx + 4, cy + 7),
        (cx + 3 - tx, cy + 14), (cx - 3 - tx, cy + 14)
    ], CP['sk_d'])
    c.fill_poly([
        (cx - 2, cy + 7), (cx + 4, cy + 7),
        (cx + 3 - tx, cy + 14), (cx - 2 - tx, cy + 14)
    ], CP['sk_m'])
    c.line(cx + 2, cy + 8, cx + 2 - tx, cy + 13, CP['sk_l'])
    # Soft cast shadow beneath jawline onto neck
    c.rect(cx - 3, cy + 7, cx + 4, cy + 9, CP['sk_dd'])

    # Tucked natural ears with subtle inner hollow
    c.fill_ellipse(cx - 6.5, cy, 1.8, 3.0, CP['sk_d'])
    c.px(cx - 6, cy, CP['sk_dd'])
    c.fill_ellipse(cx + 6.5, cy, 1.8, 3.0, CP['sk_m'])
    c.px(cx + 7, cy - 1, CP['sk_l'])

    # Sculpted masculine face oval (slightly taller & wider for great hero readability!)
    face_pts = [
        (cx - 5, cy - 6), (cx + 5, cy - 6), (cx + 6, cy - 2),
        (cx + 6, cy + 3), (cx + 4, cy + 7), (cx - 3, cy + 7),
        (cx - 5, cy + 3), (cx - 5, cy - 2)
    ]
    c.fill_poly(face_pts, CP['sk_m'])
    # Soft facial plane shading (cool left side, warm firelight right cheek & temple!)
    for y in range(cy - 6, cy + 8):
        for x in range(cx - 5, cx + 7):
            if c.get(x, y) != CP['sk_m']:
                continue
            nx = (x - cx) / 5.5
            ny = (y - cy) / 6.5
            if x <= cx - 4 or (y >= cy + 6 and x < cx + 2):
                c.px(x, y, CP['sk_d'])
            elif x >= cx + 4 and y >= cy - 4 and y <= cy + 4:
                c.px(x, y, CP['sk_hi'] if (y in (cy - 1, cy) and x == cx + 5) else CP['sk_l'])
            elif ny < -0.5 and nx > 0.15:
                c.px(x, y, CP['sk_l'])

    # Full, volumetric swept wavy golden-honey hair crown with rich strand clusters!
    hair_rows = [
        ".....hhhLLLLhh...",
        "...hhLLLLllllMMh.",
        "..hLLlSSSlllMMlMh",
        ".hLLllMMlllMMddMh",
        ".hllMMhhLLMMdddM.",
        ".hMMdd..hh..ddMd.",
        ".hMdd........dMd.",
        ".hdd..........dd.",
        "..d............d.",
    ]
    hcmap = {
        'h': CP['hr_dd'], 'd': CP['hr_d'], 'M': CP['hr_m'],
        'l': CP['hr_l'], 'L': CP['hr_hi'], 'S': CP['hr_sp'],
    }
    c.stamp_map(cx - 8, cy - 12, hair_rows, hcmap)
    # Extra side wave curl framing left temple & neat sideburns
    c.px(cx - 6, cy - 7, CP['hr_l'])
    c.px(cx - 5, cy - 8, CP['hr_hi'])
    c.rect(cx - 6, cy - 4, cx - 5, cy, CP['hr_d'])
    c.rect(cx + 5, cy - 4, cx + 6, cy, CP['hr_m'])

    # Expressive sculpted dark brows
    by = cy - 4 if brow_up else cy - 3
    c.rect(cx - 4, by, cx - 1, by + 1, CP['hr_dd'])
    c.px(cx - 4, by + 1, CP['hr_d'])
    c.rect(cx + 2, by, cx + 5, by + 1, CP['hr_d'])
    c.px(cx + 4, by + 1, CP['hr_dd'])

    # Crisp expressive eyes (slight warm glance toward fire if look_right)
    eo = 1 if look_right else 0
    if blink:
        c.rect(cx - 4, cy - 1, cx - 1, cy, CP['sk_dd'])
        c.rect(cx + 2, cy - 1, cx + 5, cy, CP['sk_dd'])
    else:
        # Left eye
        c.px(cx - 3 + eo, cy - 2, CP['eye'])
        c.px(cx - 2 + eo, cy - 2, CP['eye'])
        c.px(cx - 3 + eo, cy - 1, CP['eye'])
        c.px(cx - 2 + eo, cy - 1, CP['eye'])
        c.px(cx - 2 + eo, cy - 2, hex_rgb('#3a2418'))  # tiny warm brow reflection
        # Right eye
        c.px(cx + 2 + eo, cy - 2, CP['eye'])
        c.px(cx + 3 + eo, cy - 2, CP['eye'])
        c.px(cx + 2 + eo, cy - 1, CP['eye'])
        c.px(cx + 3 + eo, cy - 1, CP['eye'])
        c.px(cx + 3 + eo, cy - 2, hex_rgb('#3a2418'))
        # Subtle lower eyelid warmth
        c.px(cx - 2 + eo, cy, CP['sk_d'])
        c.px(cx + 2 + eo, cy, CP['sk_d'])

    # Sculpted slender nose bridge & rounded tip
    c.line(cx, cy - 2, cx, cy + 1, CP['sk_l'])
    c.px(cx + 1, cy - 1, CP['sk_l'])
    c.px(cx + 1, cy, CP['sk_hi'])
    c.px(cx + 1, cy + 1, CP['sk_hi'])
    c.px(cx - 1, cy + 1, CP['sk_d'])
    c.px(cx, cy + 2, CP['sk_dd'])

    # Lush thick drooping dark-espresso handlebar mustache!
    mus_rows = [
        "...ddMMmmMMdd...",
        "..dMMmmddmmMMd..",
        ".dMMd......dMMd.",
        ".dd..........dd.",
    ]
    mcmap = {'d': CP['mu_dd'], 'M': CP['mu_d'], 'm': CP['mu_m']}
    c.stamp_map(cx - 7, cy + 2, mus_rows, mcmap)
    c.px(cx - 3, cy + 2, CP['mu_l'])
    c.px(cx + 3, cy + 2, CP['mu_l'])
    c.px(cx - 1, cy + 2, CP['mu_l'])

    # Mouth lip-sync state directly under mustache
    if mouth == 0:
        c.rect(cx - 1, cy + 4, cx + 3, cy + 5, CP['sk_d'])
    elif mouth == 1:
        # Warm gentle smile!
        c.rect(cx - 2, cy + 4, cx + 3, cy + 5, CP['sk_d'])
        c.px(cx - 1, cy + 5, CP['lip'])
        c.px(cx, cy + 5, CP['lip'])
        c.px(cx + 1, cy + 5, CP['lip'])
    elif mouth == 2:
        # Half-open conversational mouth
        c.rect(cx - 1, cy + 4, cx + 3, cy + 5, CP['out'])
        c.rect(cx, cy + 4, cx + 2, cy + 5, CP['tongue'])
    else:
        # Open vowel mouth with crisp hint of upper teeth
        c.rect(cx - 2, cy + 4, cx + 3, cy + 6, CP['out'])
        c.rect(cx - 1, cy + 4, cx + 2, cy + 5, CP['sh_m'])
        c.rect(cx - 1, cy + 5, cx + 2, cy + 6, CP['tongue'])


def draw_side_head(c: PixelCanvas, cx, cy, mouth=0, blink=False):
    """
    Slightly LARGER right-facing side-profile head with rich swept wavy hair & sharp profile nose!
    """
    # Solid neck tapering down smoothly into sloped white collar
    c.rect(cx - 3, cy + 5, cx + 4, cy + 12, CP['sk_d'])
    c.rect(cx - 2, cy + 5, cx + 4, cy + 12, CP['sk_m'])
    c.rect(cx + 2, cy + 5, cx + 4, cy + 11, CP['sk_l'])

    # Full skull backing so hair wraps seamlessly around nape & back
    c.fill_ellipse(cx - 1.5, cy - 2.0, 6.2, 8.2, CP['hr_m'])
    # Sculpted profile face block
    face_pts = [
        (cx - 1, cy - 7), (cx + 5, cy - 7), (cx + 6, cy - 2),
        (cx + 6, cy + 5), (cx + 4, cy + 7), (cx - 2, cy + 7), (cx - 2, cy - 2)
    ]
    c.fill_poly(face_pts, CP['sk_m'])
    c.rect(cx + 3, cy - 6, cx + 6, cy + 5, CP['sk_l'])
    # Sharp handsome profile nose!
    c.fill_poly([(cx + 5, cy - 2), (cx + 9, cy + 1), (cx + 5, cy + 2)], CP['sk_l'])
    c.px(cx + 8, cy + 1, CP['sk_hi'])
    c.px(cx + 6, cy + 2, CP['sk_d'])
    # Jawline shadow
    c.rect(cx - 1, cy + 6, cx + 5, cy + 7, CP['sk_d'])
    c.px(cx + 3, cy + 5, CP['sk_hi'])

    # Lush sculpted wavy swept-back golden-honey hair!
    hair_rows = [
        "...hhLLLLLLhh..",
        ".hhLLlSSSSllMh.",
        "hLLllMMllMMlMMh",
        "hllMMlMMdddMMMh",
        "hMMMddMMh..dd..",
        "hMMddMdh...h...",
        "hMMdMd.........",
        ".hMMd..........",
        "..hMd..........",
        "...hd..........",
        "...h...........",
    ]
    hcmap = {
        'h': CP['hr_dd'], 'd': CP['hr_d'], 'M': CP['hr_m'],
        'l': CP['hr_l'], 'L': CP['hr_hi'], 'S': CP['hr_sp'],
    }
    c.stamp_map(cx - 8, cy - 11, hair_rows, hcmap)
    # Front forehead swoop & highlight
    c.rect(cx - 1, cy - 10, cx + 5, cy - 8, CP['hr_l'])
    c.line(cx - 2, cy - 10, cx + 4, cy - 10, CP['hr_hi'])
    c.rect(cx + 4, cy - 9, cx + 6, cy - 6, CP['hr_d'])
    # Neat sideburn & tucked ear
    c.rect(cx - 2, cy - 3, cx + 1, cy + 3, CP['hr_d'])
    c.fill_ellipse(cx - 1, cy + 1, 1.8, 2.5, CP['sk_d'])
    c.px(cx - 1, cy, CP['sk_m'])
    c.px(cx, cy + 1, CP['sk_m'])

    # Side-profile hair & mustache synced cleanly to `refface.png` golden-honey & espresso palette!
    # Brow & crisp dark eye with subtle white sclera glint!
    c.rect(cx + 2, cy - 4, cx + 6, cy - 3, CP['hr_dd'])
    if blink:
        c.rect(cx + 3, cy - 2, cx + 6, cy - 1, CP['sk_dd'])
    else:
        c.rect(cx + 3, cy - 2, cx + 5, cy, CP['eye'])
        c.px(cx + 5, cy - 1, hex_rgb('#f6f2ea'))  # crisp white sclera glint matching refface.png!
        c.px(cx + 4, cy - 2, hex_rgb('#3a2418'))

    # Projecting thick curled-tip handlebar mustache (clean peach chin visible beneath!)
    c.fill_poly([(cx + 1, cy + 2), (cx + 7, cy + 2), (cx + 9, cy + 3), (cx + 8, cy + 4), (cx + 5, cy + 4), (cx + 1, cy + 3)], CP['mu_d'])
    c.line(cx + 1, cy + 3, cx + 7, cy + 4, CP['mu_dd'])
    c.px(cx + 3, cy + 2, CP['mu_l'])
    c.px(cx + 6, cy + 2, CP['mu_l'])
    c.px(cx + 9, cy + 2, CP['mu_dd'])  # upward curled waxed mustache tip!
    # Clean warm peach chin below mustache
    c.rect(cx + 2, cy + 4, cx + 5, cy + 6, CP['sk_m'])
    c.rect(cx + 4, cy + 4, cx + 6, cy + 6, CP['sk_l'])
    c.rect(cx + 2, cy + 6, cx + 5, cy + 7, CP['sk_d'])

    if mouth == 2:
        c.rect(cx + 3, cy + 4, cx + 5, cy + 5, CP['out'])


def _curved_limb(c: PixelCanvas, pts, widths, col_dd, col_m, col_l=None, col_hi=None):
    """Butter-smooth organic tapered curved limb with directional firelight velvet shading!"""
    segs = []
    if len(pts) == 3:
        p0, p1, p2 = pts
        w0, w1, w2 = widths
        for i in range(31):
            t = i / 30.0
            mt = 1.0 - t
            x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            w = mt * mt * w0 + 2 * mt * t * w1 + t * t * w2
            segs.append((x, y, w))
    else:
        for i in range(len(pts) - 1):
            p0, p1 = pts[i], pts[i + 1]
            w0, w1 = widths[i], widths[i + 1]
            for j in range(15):
                t = j / 14.0
                segs.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, w0 + (w1 - w0) * t))

    # Paint shaded tapered disks in 3 layered passes (shadow -> mid -> lit) so seam is silky smooth!
    normals = []
    for i, (x, y, w) in enumerate(segs):
        tx = segs[min(len(segs) - 1, i + 1)][0] - segs[max(0, i - 1)][0]
        ty = segs[min(len(segs) - 1, i + 1)][1] - segs[max(0, i - 1)][1]
        ln = max(0.001, math.hypot(tx, ty))
        nx, ny = -ty / ln, tx / ln
        if nx * 0.45 - ny * 0.85 < 0:
            nx, ny = -nx, -ny
        normals.append((nx, ny))

    for (x, y, w) in segs:
        c.fill_ellipse(x, y, w * 0.5, w * 0.5, col_dd)
    for (x, y, w), (nx, ny) in zip(segs, normals):
        r = w * 0.5
        c.fill_ellipse(x + nx * r * 0.22, y + ny * r * 0.22, r * 0.80, r * 0.80, col_m)
    if col_l is not None:
        for (x, y, w), (nx, ny) in zip(segs, normals):
            r = w * 0.5
            c.fill_ellipse(x + nx * r * 0.36, y + ny * r * 0.36, r * 0.48, r * 0.48, col_l)
    if col_hi is not None:
        for i, ((x, y, w), (nx, ny)) in enumerate(zip(segs, normals)):
            if 2 <= i <= len(segs) - 3:
                r = w * 0.5
                c.px(round(x + nx * r * 0.72), round(y + ny * r * 0.72), col_hi)


def _draw_side_shoe(c: PixelCanvas, ax, ay, angle_rad=0.0, dark=False):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    def rot(px, py): return (ax + px * ca - py * sa, ay + px * sa + py * ca)
    pts = [rot(-4, -1), rot(2, -1), rot(7, 1), rot(12, 3), rot(11, 5), rot(2, 5), rot(0, 4), rot(-4, 5)]
    c.fill_poly(pts, CP['sho_d'] if dark else CP['sho_m'])
    c.line(round(rot(1, -1)[0]), round(rot(1, -1)[1]), round(rot(10, 2)[0]), round(rot(10, 2)[1]),
           CP['sho_m'] if dark else CP['sho_hi'])
    c.line(round(rot(-4, 5)[0]), round(rot(-4, 5)[1]), round(rot(11, 5)[0]), round(rot(11, 5)[1]),
           CP['sho_dd'])
    c.px(round(rot(8, 2)[0]), round(rot(8, 2)[1]), CP['sho_hi'] if not dark else CP['sho_l'])


def _draw_relaxed_oxford_34(c: PixelCanvas, ax, ay, dangling=False):
    if dangling:
        pts = [
            (ax - 2, ay - 2), (ax + 4, ay - 4), (ax + 10, ay + 2),
            (ax + 11, ay + 6), (ax + 5, ay + 7), (ax + 1, ay + 4), (ax - 3, ay + 2)
        ]
        c.fill_poly(pts, CP['sho_m'])
        c.line(ax + 3, ay - 3, ax + 10, ay + 2, CP['sho_hi'])
        c.line(ax + 4, ay - 1, ax + 8, ay + 3, CP['sho_l'])
        c.line(ax - 2, ay + 2, ax + 6, ay + 7, CP['sho_dd'])
        c.px(ax + 7, ay + 2, CP['sho_hi'])
    else:
        pts = [
            (ax - 4, ay - 1), (ax + 4, ay - 1), (ax + 12, ay + 2),
            (ax + 13, ay + 5), (ax + 3, ay + 5), (ax - 4, ay + 5)
        ]
        c.fill_poly(pts, CP['sho_m'])
        c.line(ax + 1, ay - 1, ax + 11, ay + 2, CP['sho_hi'])
        c.line(ax + 2, ay, ax + 9, ay + 2, CP['sho_l'])
        c.rect(ax - 4, ay + 4, ax + 13, ay + 5, CP['sho_dd'])
        c.px(ax + 2, ay + 4, CP['sho_d'])


def _draw_sculpted_hand(c: PixelCanvas, hx, hy, mode='draped', right_side=True):
    """Natural sculpted pixel-art gentleman hands with thumb & curled finger silhouettes!"""
    s = 1 if right_side else -1
    if mode == 'draped':
        # Softly curled relaxed fingers hanging gracefully off scroll armrest
        pts = [
            (hx - 2 * s, hy - 2), (hx + 4 * s, hy - 1), (hx + 6 * s, hy + 4),
            (hx + 5 * s, hy + 8), (hx + 2 * s, hy + 7), (hx, hy + 3), (hx - 2 * s, hy + 2)
        ]
        c.fill_poly(pts, CP['sk_m'])
        c.line(hx - 1 * s, hy - 2, hx + 4 * s, hy, CP['sk_hi'])
        c.px(hx + 5 * s, hy + 3, CP['sk_l'])
        c.px(hx + 4 * s, hy + 6, CP['sk_d'])
        c.px(hx + 2 * s, hy + 5, CP['sk_d'])
    elif mode == 'lap':
        # Calm relaxed hand resting softly atop crossed thigh (zero cigar/pipe!)
        pts = [
            (hx - 3, hy - 2), (hx + 4, hy - 2), (hx + 7, hy + 2),
            (hx + 5, hy + 4), (hx - 2, hy + 4), (hx - 4, hy + 1)
        ]
        c.fill_poly(pts, CP['sk_m'])
        c.line(hx - 2, hy - 2, hx + 4, hy - 2, CP['sk_hi'])
        c.px(hx + 5, hy + 1, CP['sk_l'])
        c.px(hx + 4, hy + 3, CP['sk_d'])
        c.px(hx + 1, hy + 3, CP['sk_d'])
    elif mode == 'open':
        # Expressive open-palm conversational gesture (talking!)
        pts = [
            (hx - 2 * s, hy + 1), (hx + 2 * s, hy - 3), (hx + 6 * s, hy - 5),
            (hx + 8 * s, hy - 2), (hx + 6 * s, hy + 2), (hx + 1 * s, hy + 3)
        ]
        c.fill_poly(pts, CP['sk_m'])
        c.line(hx + 1 * s, hy - 3, hx + 6 * s, hy - 5, CP['sk_hi'])
        c.px(hx + 7 * s, hy - 2, CP['sk_l'])
        c.px(hx + 1 * s, hy + 2, CP['sk_d'])
    elif mode == 'point':
        # Gentle chest-level storytelling gesture for left hand
        pts = [
            (hx - 3, hy + 1), (hx + 1, hy - 4), (hx + 5, hy - 5),
            (hx + 6, hy - 1), (hx + 4, hy + 3), (hx - 1, hy + 3)
        ]
        c.fill_poly(pts, CP['sk_m'])
        c.line(hx, hy - 4, hx + 5, hy - 5, CP['sk_hi'])
        c.px(hx + 5, hy - 2, CP['sk_l'])
        c.px(hx + 2, hy + 2, CP['sk_d'])


def _build_seated_layers():
    """
    Gorgeous C-curve reclining relaxed gentleman seated deep inside the plush armchair!
    NO pipe/cigar. Bigger expressive head. Butter-smooth curved arms & legs.
    Modular PNG layers share exact (100x124) canvas anchored at room (58, 134).
    """
    OX, OY = 58, 134
    SW, SH = 100, 124
    def lx(rx): return rx - OX
    def ly(ry): return ry - OY

    # ---- 1. Deep Ambient Contact Shadow ----
    shadow = PixelCanvas(SW, SH)
    shadow.fill_ellipse(lx(91), ly(207), 24.0, 9.0, rgba(14, 3, 6, 155))
    shadow.fill_ellipse(lx(86), ly(185), 18.0, 18.0, rgba(14, 3, 6, 115))
    shadow.fill_ellipse(lx(117), ly(250), 11.5, 3.0, rgba(12, 5, 4, 165))
    shadow.fill_ellipse(lx(129), ly(190), 8.5, 3.5, rgba(14, 3, 6, 130))

    # ---- 2. Back / Supporting Leg + Grounded Cognac Oxford ----
    leg_back = PixelCanvas(SW, SH)
    _curved_limb(leg_back,
                 [(lx(82), ly(207)), (lx(98), ly(208)), (lx(113), ly(210))],
                 [13.5, 12.2, 10.6], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    _curved_limb(leg_back,
                 [(lx(112), ly(209)), (lx(113), ly(228)), (lx(113), ly(244))],
                 [10.2, 8.2, 6.8], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    leg_back.rect(lx(110), ly(243), lx(116), ly(246), CP['out'])
    _draw_relaxed_oxford_34(leg_back, lx(112), ly(245), dangling=False)
    add_pixel_outline(leg_back, CP['out'], diagonal=False)

    # ---- 3. Crossed Foreground Leg: SPLIT into LOCKED thigh + 3 crisp swinging lower-shin frames! ----
    # Thigh is permanently anchored beneath the jacket skirt — ZERO detached hip/butt popping!
    leg_cross_thigh = PixelCanvas(SW, SH)
    _curved_limb(leg_cross_thigh,
                 [(lx(77), ly(204)), (lx(96), ly(200)), (lx(115), ly(201))],
                 [14.0, 12.8, 10.6], CP['st_d'], CP['st_m'], CP['st_ll'], CP['st_hi'])
    add_pixel_outline(leg_cross_thigh, CP['st_dd'], diagonal=False)

    # 3 crisp pixel-exact lower shin + shoe frames pivoting cleanly FROM THE KNEE (115, 202)!
    def make_shin_frame(ankle_x, ankle_y, shoe_dx, shoe_dy):
        sc = PixelCanvas(SW, SH)
        mid_x = (115 + ankle_x) * 0.5 + 1.0
        mid_y = (202 + ankle_y) * 0.5 - 0.5
        _curved_limb(sc,
                     [(lx(114), ly(201)), (lx(mid_x), ly(mid_y)), (lx(ankle_x), ly(ankle_y))],
                     [10.2, 8.2, 6.4], CP['st_d'], CP['st_l'], CP['st_ll'], CP['st_hi'])
        sc.fill_ellipse(lx(ankle_x), ly(ankle_y + 1), 3.0, 2.8, CP['out'])
        _draw_relaxed_oxford_34(sc, lx(ankle_x + shoe_dx), ly(ankle_y + shoe_dy), dangling=True)
        add_pixel_outline(sc, CP['out'], diagonal=False)
        # Softly erase ONLY the dark outline pixels right on top of the locked thigh seam (no visible ball!)
        for dy in range(-5, 6):
            for dx in range(-6, 3):
                px_x, px_y = lx(114 + dx), ly(201 + dy)
                if sc.get(px_x, px_y) == CP['out'] and leg_cross_thigh.get(px_x, px_y)[3] > 0:
                    sc.px(px_x, px_y, rgba(0, 0, 0, 0))
        return sc

    shin_0 = make_shin_frame(135, 225, 1, 2)  # relaxed tucked down slightly
    shin_1 = make_shin_frame(138, 224, 1, 2)  # neutral classic relaxed angle
    shin_2 = make_shin_frame(141, 222, 2, 2)  # gently swung out during speech!

    # Static composite leg_cross for full PNG export
    leg_cross = PixelCanvas(SW, SH)
    leg_cross.alpha_composite(leg_cross_thigh)
    leg_cross.alpha_composite(shin_1)

    # ---- 4. Soft Reclining C-Curve Velvet Torso (broad smooth shoulder bridge into arms!) ----
    torso = PixelCanvas(SW, SH)
    body_pts = [
        (lx(72), ly(179)), (lx(76), ly(172)), (lx(84), ly(169)),
        (lx(98), ly(169)), (lx(105), ly(172)), (lx(109), ly(179)),
        (lx(107), ly(194)), (lx(101), ly(206)), (lx(80), ly(209)),
        (lx(73), ly(203)), (lx(72), ly(192))
    ]
    torso.fill_poly(body_pts, CP['st_m'])
    for y in range(ly(169), ly(210)):
        for x in range(lx(70), lx(111)):
            if torso.get(x, y)[3] == 0:
                continue
            nx = (x - lx(90)) / 18.5
            ny = (y - ly(189)) / 20.0
            lum = 0.44 + nx * 0.42 - ny * 0.14
            b = BAYER4[y & 3, x & 3]
            if lum < 0.20 + b * 0.06: col = CP['st_dd']
            elif lum < 0.38 + b * 0.06: col = CP['st_d']
            elif lum < 0.60 + b * 0.06: col = CP['st_m']
            elif lum < 0.78 + b * 0.06: col = CP['st_l']
            else: col = CP['st_ll']
            torso.px(x, y, col)

    # Draped curved lower jacket hem overlapping thigh seamlessly (locks hip visually!)
    torso.fill_poly([(lx(72), ly(200)), (lx(90), ly(201)), (lx(87), ly(210)), (lx(71), ly(207))], CP['st_d'])
    torso.line(lx(73), ly(200), lx(89), ly(201), CP['st_m'])
    torso.line(lx(72), ly(207), lx(86), ly(209), CP['st_dd'])

    # Crisp clean ivory open-collar shirt reclining with torso — open V-notch showing warm neck!
    torso.fill_poly([(lx(86), ly(169)), (lx(96), ly(169)), (lx(95), ly(196)), (lx(89), ly(198)), (lx(86), ly(182))], CP['sh_l'])
    torso.fill_poly([(lx(91), ly(169)), (lx(96), ly(169)), (lx(95), ly(196)), (lx(91), ly(197))], CP['sh_hi'])
    torso.line(lx(86), ly(170), lx(89), ly(197), CP['sh_m'])
    # Relaxed open collar wings flanking the visible neck!
    torso.fill_poly([(lx(84), ly(168)), (lx(89), ly(170)), (lx(86), ly(174))], CP['sh_hi'])
    torso.fill_poly([(lx(98), ly(168)), (lx(93), ly(170)), (lx(96), ly(174))], CP['sh_hi'])
    # Subtle open-collar skin V-neck triangle connecting neck smoothly into shirt
    torso.fill_poly([(lx(88), ly(168)), (lx(94), ly(168)), (lx(91), ly(174))], CP['sk_m'])
    torso.line(lx(88), ly(168), lx(90), ly(173), CP['sk_d'])
    torso.line(lx(94), ly(168), lx(92), ly(173), CP['sk_l'])

    # Smooth curved velvet lapels
    torso.fill_poly([(lx(83), ly(169)), (lx(87), ly(171)), (lx(90), ly(198)), (lx(82), ly(183))], CP['st_l'])
    torso.line(lx(84), ly(170), lx(88), ly(194), CP['st_ll'])
    torso.fill_poly([(lx(95), ly(171)), (lx(99), ly(169)), (lx(101), ly(184)), (lx(94), ly(198))], CP['st_ll'])
    torso.line(lx(98), ly(170), lx(99), ly(184), CP['st_hi'])

    # Crisp folded white pocket square
    torso.fill_poly([(lx(100), ly(181)), (lx(104), ly(180)), (lx(104), ly(183)), (lx(100), ly(183))], CP['sh_l'])
    torso.line(lx(100), ly(183), lx(104), ly(183), CP['sh_d'])
    add_pixel_outline(torso, CP['out'], diagonal=False)
    # Erase the horizontal outline bar across the top of the open V-neck directly in buffer
    # (note: PixelCanvas.rect skips alpha=0, so assign buf slice directly!)
    torso.buf[ly(167):ly(169), lx(88):lx(95)] = 0
    torso.rect(lx(88), ly(168), lx(94), ly(169), CP['sk_m'])
    torso.px(lx(88), ly(168), CP['sk_d'])
    torso.px(lx(93), ly(168), CP['sk_l'])

    # ---- Helper: clean velvet arm WITH organic shoulder cap blended seamlessly INTO chest! ----
    def build_arm_layer(shoulder_xy, elbow_xy, wrist_xy, hand_xy, hand_mode, is_right_arm=False):
        ac = PixelCanvas(SW, SH)
        sx, sy = shoulder_xy
        ex, ey = elbow_xy
        wx, wy = wrist_xy
        hx, hy = hand_xy

        # Upper arm -> distinct defined bent ELBOW -> forearm
        if not is_right_arm:
            _curved_limb(ac, [(lx(sx), ly(sy)), (lx(ex - 2), ly(ey - 2)), (lx(ex), ly(ey))],
                         [10.8, 9.0, 8.4], CP['st_dd'], CP['st_d'], CP['st_m'])
            _curved_limb(ac, [(lx(ex), ly(ey)), (lx((ex + wx) * 0.5), ly((ey + wy) * 0.5 + 1)), (lx(wx), ly(wy))],
                         [8.2, 7.2, 6.2], CP['st_d'], CP['st_m'], CP['st_ll'])
            # Crisp inner elbow bend crease fold!
            ac.line(lx(ex + 1), ly(ey - 2), lx(ex + 4), ly(ey - 4), CP['st_dd'])
            ac.px(lx(ex), ly(ey + 2), CP['st_m'])
            # White shirt cuff + sculpted hand
            ac.fill_poly([(lx(wx - 2), ly(wy - 2)), (lx(wx + 1), ly(wy - 3)), (lx(wx + 2), ly(wy + 3)), (lx(wx - 1), ly(wy + 4))], CP['sh_l'])
            _draw_sculpted_hand(ac, lx(hx), ly(hy), mode=hand_mode, right_side=True)
            # Soft outer outline on sleeve & hand, THEN cleanly erase ONLY the inner seam overlapping chest!
            add_pixel_outline(ac, CP['st_dd'], diagonal=False)
            for dy in range(-5, 9):
                for dx in range(0, 8):
                    px_x, px_y = lx(sx + dx), ly(sy + dy)
                    if ac.get(px_x, px_y) == CP['st_dd'] and torso.get(px_x, px_y)[3] > 0:
                        ac.px(px_x, px_y, CP['st_d'])
        else:
            # Right arm (viewer-right): upper arm drops DOWN from chest shoulder to DISTINCT ELBOW on armrest!
            _curved_limb(ac, [(lx(sx), ly(sy)), (lx(sx + 5), ly((sy + ey) * 0.5)), (lx(ex), ly(ey))],
                         [10.8, 9.0, 8.6], CP['st_d'], CP['st_l'], CP['st_ll'], CP['st_hi'])
            _curved_limb(ac, [(lx(ex), ly(ey)), (lx((ex + wx) * 0.5), ly((ey + wy) * 0.5 + 1)), (lx(wx), ly(wy))],
                         [8.4, 7.2, 6.2], CP['st_d'], CP['st_l'], CP['st_ll'], CP['st_hi'])
            # Clear inner elbow bend crease & outer elbow roundness!
            ac.line(lx(ex - 2), ly(ey - 2), lx(ex + 2), ly(ey - 4), CP['st_dd'])
            ac.line(lx(ex - 2), ly(ey - 1), lx(ex + 1), ly(ey - 3), CP['st_d'])
            ac.fill_ellipse(lx(ex), ly(ey + 1), 3.4, 2.8, CP['st_l'])
            ac.px(lx(ex + 1), ly(ey + 2), CP['st_ll'])
            # White shirt cuff & sculpted hand
            ac.fill_poly([(lx(wx - 2), ly(wy - 2)), (lx(wx + 2), ly(wy - 2)), (lx(wx + 2), ly(wy + 3)), (lx(wx - 1), ly(wy + 3))], CP['sh_hi'])
            _draw_sculpted_hand(ac, lx(hx), ly(hy), mode=hand_mode, right_side=True)
            add_pixel_outline(ac, CP['st_dd'], diagonal=False)
            # Cleanly erase ONLY inner dark seam overlapping chest velvet (zero glossy ball joint!)
            for dy in range(-5, 9):
                for dx in range(-8, 1):
                    px_x, px_y = lx(sx + dx), ly(sy + dy)
                    if ac.get(px_x, px_y) == CP['st_dd'] and torso.get(px_x, px_y)[3] > 0:
                        ac.px(px_x, px_y, CP['st_l'])
        return ac

    # ---- 5. Viewer-Left Arm (shoulder anchored cleanly inside torso, clear elbow bent on ribs!) ----
    arm_lap = build_arm_layer(
        shoulder_xy=(77, 174), elbow_xy=(74, 198), wrist_xy=(96, 196), hand_xy=(100, 196),
        hand_mode='lap', is_right_arm=False
    )
    arm_lap_talk = build_arm_layer(
        shoulder_xy=(77, 174), elbow_xy=(74, 198), wrist_xy=(94, 185), hand_xy=(98, 184),
        hand_mode='point', is_right_arm=False
    )

    # ---- 6. Viewer-Right Arm (LEFT ARM anatomically — drops to REAL ELBOW resting on scroll armrest!) ----
    # When talking, elbow stays comfortably anchored on armrest while forearm lifts naturally!
    arm_rest = build_arm_layer(
        shoulder_xy=(103, 174), elbow_xy=(113, 189), wrist_xy=(127, 188), hand_xy=(130, 188),
        hand_mode='draped', is_right_arm=True
    )
    arm_rest_talk = build_arm_layer(
        shoulder_xy=(103, 174), elbow_xy=(113, 189), wrist_xy=(126, 179), hand_xy=(129, 178),
        hand_mode='open', is_right_arm=True
    )

    # ---- 7. Ultra-detailed `refface.png` Head Variants (100% locked steady brows!) ----
    from refface_head import build_refface_heads
    rf_heads = build_refface_heads()
    # Raise head 4px so a crisp sculpted neck shows cleanly above the open ivory shirt collar!
    hx_nat = lx(91) - 10
    hy_nat = ly(141)

    # Replace dark bottom jaw-line bar on neck with warm neck skin so jaw -> neck flows cleanly!
    def make_head(expr_key):
        hc = PixelCanvas(SW, SH)
        hc.fill_poly([
            (lx(87), ly(162)), (lx(95), ly(162)),
            (lx(95), ly(172)), (lx(87), ly(172))
        ], CP['sk_m'])
        hc.rect(lx(87), ly(162), lx(89), ly(172), CP['sk_d'])
        hc.rect(lx(93), ly(162), lx(95), ly(172), CP['sk_l'])
        hc.rect(lx(88), ly(165), lx(94), ly(166), CP['sk_d'])
        hc.line(lx(86), ly(164), lx(86), ly(170), CP['out'])
        hc.line(lx(95), ly(164), lx(95), ly(170), CP['out'])
        hc.alpha_composite(rf_heads['native'][expr_key], hx_nat, hy_nat)
        # Clear any dark outline bar across center of neck row (y=165..167, x=88..94)
        for yy in range(ly(164), ly(168)):
            for xx in range(lx(88), lx(94)):
                col = hc.get(xx, yy)
                if col[3] > 0 and max(col[0], col[1], col[2]) < 55:
                    hc.px(xx, yy, CP['sk_d'] if yy <= ly(165) else CP['sk_m'])
        return hc

    heads = {
        'head_idle':  make_head('idle'),
        'head_smile': make_head('smile'),
        'head_blink': make_head('blink'),
        'head_talk1': make_head('talk1'),
        'head_talk2': make_head('talk2'),
    }

    # Composite final relaxed seated pose (head tucked cleanly behind shirt collar!)
    sitting_full = PixelCanvas(SW, SH)
    sitting_full.alpha_composite(leg_back)
    sitting_full.alpha_composite(heads['head_idle'])
    sitting_full.alpha_composite(torso)
    sitting_full.alpha_composite(leg_cross_thigh)
    sitting_full.alpha_composite(shin_1)
    sitting_full.alpha_composite(arm_rest)
    sitting_full.alpha_composite(arm_lap)
    add_pixel_outline(sitting_full, CP['out'], diagonal=False)

    return {
        'shadow': shadow,
        'leg_back': leg_back,
        'torso': torso,
        'leg_cross_thigh': leg_cross_thigh,
        'leg_cross_shin_0': shin_0,
        'leg_cross_shin_1': shin_1,
        'leg_cross_shin_2': shin_2,
        'leg_cross': leg_cross,
        'arm_lap': arm_lap,
        'arm_lap_talk': arm_lap_talk,
        'arm_rest': arm_rest,
        'arm_rest_talk': arm_rest_talk,
        'sitting_full': sitting_full,
        'heads_hd': rf_heads['hd'],
        **heads,
    }


def draw_walk_frame(phase_idx, total_frames=8):
    """
    Disney 12-Principles 8-frame Tall Gentleman Walk Cycle (52x122 px, feet resting y=116):
    0=Contact R, 1=Down (SQUASH!), 2=Passing, 3=Up (STRETCH!),
    4=Contact L, 5=Down (SQUASH!), 6=Passing, 7=Up (STRETCH!)
    Includes forward S-curve spine lean, heel-to-toe roll, arm lag & swinging coat tail!
    """
    W_F, H_F = 52, 122
    c = PixelCanvas(W_F, H_F)
    cx = 25

    ph = (phase_idx / float(total_frames)) * math.pi * 2.0
    # Authentic Disney vertical bounce: lowest on Down (1,5), highest on Up (3,7)!
    bob_table = [0, 3, 0, -2, 0, 3, 0, -2]
    lean_table = [1, 2, 1, 0, 1, 2, 1, 0]
    bob = bob_table[phase_idx % 8]
    lean = lean_table[phase_idx % 8]

    hip_x = cx
    hip_y = 63 + bob
    sho_x = cx + lean
    sho_y = 33 + bob

    # Graceful tall slender leg strides with heel-to-toe roll & bent passing knee!
    def leg_joints(angle_offset):
        a = ph + angle_offset
        hip_ang = math.sin(a) * 0.44
        # Pronounced knee lift during swing-through passing phase
        swing = max(0.0, math.cos(a - 0.35))
        knee_bend = 0.05 + swing * 0.68
        kx = hip_x + math.sin(hip_ang) * 26.0
        ky = hip_y + math.cos(hip_ang) * 26.0
        shin_ang = hip_ang - knee_bend
        ax = kx + math.sin(shin_ang) * 25.0
        ay = min(111.0, ky + math.cos(shin_ang) * 25.0)
        # Heel strike on forward reach, toe push-off behind!
        foot_tilt = -max(0.0, -math.sin(a)) * 0.28 + max(0.0, math.sin(a)) * 0.22
        return (kx, ky), (ax, ay), foot_tilt

    # Opposite arm swing with overlapping elbow lag (Disney Principle #5!)
    def arm_joints(angle_offset):
        a = ph + angle_offset
        u_ang = -math.sin(a) * 0.38
        # Slight phase delay on forearm for silky loose wrist swing!
        f_ang = -math.sin(a - 0.42) * 0.48 + 0.14
        ex = sho_x + math.sin(u_ang) * 16.5
        ey = sho_y + math.cos(u_ang) * 16.5
        hx = ex + math.sin(f_ang) * 15.0
        hy = ey + math.cos(f_ang) * 15.0
        return (ex, ey), (hx, hy)

    # 1. Far arm
    eb, hb = arm_joints(math.pi)
    _curved_limb(c, [(sho_x + 1, sho_y + 2), eb, hb], [6.6, 5.6, 4.8], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    c.fill_ellipse(hb[0], hb[1] + 2, 2.5, 3.0, CP['sk_d'])

    # 2. Far leg
    kb, ab, fb = leg_joints(math.pi)
    _curved_limb(c, [(hip_x, hip_y), kb, ab], [8.6, 6.8, 5.4], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    _draw_side_shoe(c, ab[0], ab[1] + 1, fb, dark=True)

    # 3. Near leg
    kf, af, ff = leg_joints(0.0)
    _curved_limb(c, [(hip_x, hip_y), kf, af], [9.0, 7.2, 5.8], CP['st_dd'], CP['st_m'], CP['st_ll'], CP['st_hi'])
    _draw_side_shoe(c, af[0], af[1] + 1, ff, dark=False)

    # 4. Slim tall tailored velvet jacket with trailing secondary-motion coat tail!
    tail_drag = 2.0 + max(0.0, lean) * 1.6 + abs(math.sin(ph - 0.5)) * 2.2
    torso = [
        (sho_x - 6, sho_y), (sho_x + 5, sho_y),
        (hip_x + 5, hip_y + 6), (hip_x - 6 - tail_drag, hip_y + 8),
        (hip_x - 6, hip_y - 4)
    ]
    c.fill_poly(torso, CP['st_m'])
    c.line(sho_x - 6, sho_y, hip_x - 6 - tail_drag, hip_y + 8, CP['st_dd'])
    c.line(sho_x + 5, sho_y, hip_x + 5, hip_y + 5, CP['st_ll'])
    # Sloped white collar & shirt front peek
    c.fill_poly([(sho_x - 4, sho_y - 3), (sho_x + 2, sho_y - 3), (sho_x + 6, sho_y + 7), (sho_x + 4, sho_y + 7)], CP['sh_l'])
    c.line(sho_x + 2, sho_y - 3, sho_x + 6, sho_y + 7, CP['sh_hi'])
    c.rect(sho_x + 4, sho_y + 7, sho_x + 6, sho_y + 17, CP['sh_hi'])

    # 5. Bigger handsome side-profile head with slight follow-through lag!
    draw_side_head(c, sho_x + 1, sho_y - 12, mouth=0, blink=False)

    # 6. Near curved velvet arm + white cuff + relaxed swinging hand
    ef, hf = arm_joints(0.0)
    _curved_limb(c, [(sho_x, sho_y + 2), ef, hf], [7.6, 6.2, 5.2], CP['st_d'], CP['st_m'], CP['st_ll'], CP['st_hi'])
    c.fill_ellipse(hf[0], hf[1], 2.6, 2.0, CP['sh_hi'])
    c.fill_ellipse(hf[0] + 0.5, hf[1] + 3, 2.9, 3.3, CP['sk_m'])
    c.px(round(hf[0] + 2), round(hf[1] + 2), CP['sk_l'])

    add_pixel_outline(c, CP['out'], diagonal=False)
    return c


def draw_standing_front():
    """Tall refined standing front idle matching Pasted image.png (larger sculpted head & curved limbs!)."""
    W_S, H_S = 54, 122
    c = PixelCanvas(W_S, H_S)
    cx = 27

    # Tall slender velvet trousers with soft crease shading
    for lx0, lx1, dark in ((cx - 8, cx - 1, False), (cx + 1, cx + 8, True)):
        col_d = CP['st_d'] if not dark else CP['st_dd']
        col_l = CP['st_ll'] if not dark else CP['st_l']
        c.rect(lx0, 65, lx1, 111, CP['st_m'])
        c.rect(lx0, 65, lx0 + 2, 111, col_d)
        c.rect(lx1 - 2, 65, lx1, 111, col_l)
        c.rect(lx0 - 1, 108, lx1 + 1, 112, CP['st_m'])

    _draw_relaxed_oxford_34(c, cx - 7, 111, dangling=False)
    _draw_relaxed_oxford_34(c, cx + 3, 111, dangling=False)

    # Smooth curved velvet arms hanging naturally flush at sides (clean relaxed hands!)
    _curved_limb(c, [(cx - 12, 34), (cx - 15, 50), (cx - 14, 65)], [7.8, 6.4, 5.4], CP['st_dd'], CP['st_d'], CP['st_m'])
    c.rect(cx - 16, 63, cx - 11, 66, CP['sh_l'])
    c.fill_ellipse(cx - 14, 69, 2.7, 3.6, CP['sk_d'])
    c.px(cx - 13, 68, CP['sk_m'])

    _curved_limb(c, [(cx + 12, 34), (cx + 15, 50), (cx + 14, 65)], [7.8, 6.4, 5.4], CP['st_m'], CP['st_l'], CP['st_hi'])
    c.rect(cx + 11, 63, cx + 16, 66, CP['sh_hi'])
    c.fill_ellipse(cx + 14, 69, 2.7, 3.6, CP['sk_m'])
    c.px(cx + 15, 68, CP['sk_l'])

    # Tailored velvet jacket with smooth rounded shoulders & slim hourglass waist
    torso = [
        (cx - 13, 33), (cx - 7, 29), (cx + 7, 29), (cx + 13, 33),
        (cx + 10, 52), (cx + 12, 69), (cx - 12, 69), (cx - 10, 52)
    ]
    c.fill_poly(torso, CP['st_m'])
    c.fill_poly([(cx - 13, 33), (cx - 8, 30), (cx - 7, 69), (cx - 12, 69)], CP['st_d'])
    c.fill_poly([(cx + 8, 30), (cx + 13, 33), (cx + 12, 69), (cx + 7, 69)], CP['st_l'])
    c.line(cx, 56, cx, 69, CP['st_dd'])

    # Crisp clean ivory open-collar shirt V-front
    c.fill_poly([(cx - 5, 29), (cx + 5, 29), (cx + 2, 53), (cx - 2, 53)], CP['sh_l'])
    c.rect(cx - 2, 29, cx + 2, 53, CP['sh_hi'])
    c.line(cx - 4, 29, cx - 2, 52, CP['sh_m'])
    c.fill_poly([(cx - 6, 28), (cx - 2, 29), (cx - 5, 33)], CP['sh_hi'])
    c.fill_poly([(cx + 6, 28), (cx + 2, 29), (cx + 5, 33)], CP['sh_hi'])
    c.fill_poly([(cx - 7, 29), (cx - 4, 29), (cx - 1, 55), (cx - 8, 42)], CP['st_l'])
    c.fill_poly([(cx + 4, 29), (cx + 7, 29), (cx + 8, 42), (cx + 1, 55)], CP['st_ll'])
    c.line(cx + 5, 30, cx + 6, 43, CP['st_hi'])

    # Open-collar skin V-neck notch + sculpted neck showing naturally under `refface.png` head!
    c.fill_poly([(cx - 3, 25), (cx + 3, 25), (cx + 3, 31), (cx - 3, 31)], CP['sk_m'])
    c.rect(cx - 3, 25, cx - 1, 31, CP['sk_d'])
    c.rect(cx + 1, 25, cx + 3, 31, CP['sk_l'])
    c.fill_poly([(cx - 3, 29), (cx + 3, 29), (cx, 34)], CP['sk_m'])
    # Detailed `refface.png` head seated cleanly above visible neck!
    from refface_head import build_refface_heads
    rf_nat = build_refface_heads()['native']['idle']
    c.alpha_composite(rf_nat, cx - 10, 1)
    add_pixel_outline(c, CP['out'], diagonal=False)
    return c


def draw_sit_transition_frame(step_idx, seated_final):
    """
    Disney 6-frame Pivot + Sit-Down sequence with ANTICIPATION, FORWARD LEAN,
    CUSHION SQUASH, and SMOOTH LEG CROSS into `seated_final`!
    Shared canvas: 100x124 px anchored in room at (58, 134).
    """
    OX, OY = 58, 134
    SW, SH = 100, 124
    c = PixelCanvas(SW, SH)
    def lx(rx): return rx - OX
    def ly(ry): return ry - OY

    if step_idx == 0:
        c.alpha_composite(draw_walk_frame(0, 8), lx(72), ly(134))
        return c

    if step_idx == 1:
        # Pivot to 3/4 view — subtle anticipation before bending!
        c.alpha_composite(draw_standing_front(), lx(66), ly(135))
        return c

    if step_idx == 5:
        return seated_final

    # Frame 2 (anticipate/bend forward), 3 (reach arm to scroll & drop), 4 (cushion SQUASH + lift leg!)
    poses = {
        2: dict(hip_x=90, hip_y=194, sho_x=94, sho_y=166, knee_l=101, knee_r=111, ky=216, cross=0.0),
        3: dict(hip_x=88, hip_y=201, sho_x=92, sho_y=170, knee_l=103, knee_r=113, ky=212, cross=0.0),
        4: dict(hip_x=86, hip_y=208, sho_x=89, sho_y=173, knee_l=107, knee_r=113, ky=209, cross=0.4),
    }
    p = poses[step_idx]

    # Far leg planted
    _curved_limb(c, [(lx(p['hip_x'] + 2), ly(p['hip_y'])), (lx(p['knee_r']), ly(p['ky'])), (lx(113), ly(244))],
                 [12.0, 10.0, 7.2], CP['bk_dd'], CP['bk_m'], CP['bk_l'])
    _draw_relaxed_oxford_34(c, lx(112), ly(245), dangling=False)

    # Near leg planted or lifting smoothly to cross over knee
    if p['cross'] < 0.1:
        _curved_limb(c, [(lx(p['hip_x'] - 4), ly(p['hip_y'] + 1)), (lx(p['knee_l']), ly(p['ky'] + 1)), (lx(102), ly(244))],
                     [12.5, 10.4, 7.4], CP['st_d'], CP['st_m'], CP['st_ll'])
        _draw_relaxed_oxford_34(c, lx(100), ly(245), dangling=False)
    else:
        _curved_limb(c, [(lx(p['hip_x'] - 5), ly(p['hip_y'] - 1)), (lx(110), ly(203)), (lx(128), ly(229))],
                     [13.0, 10.8, 6.8], CP['st_d'], CP['st_l'], CP['st_ll'], CP['st_hi'])
        _draw_relaxed_oxford_34(c, lx(128), ly(231), dangling=True)

    # Soft rounded reclining velvet torso
    sx, sy, hx, hy = p['sho_x'], p['sho_y'], p['hip_x'], p['hip_y']
    body = [
        (lx(sx - 16), ly(sy + 7)), (lx(sx - 11), ly(sy)), (lx(sx - 4), ly(sy - 2)),
        (lx(sx + 9), ly(sy - 2)), (lx(sx + 15), ly(sy + 2)), (lx(sx + 17), ly(sy + 8)),
        (lx(hx + 14), ly(hy + 2)), (lx(hx - 14), ly(hy + 3))
    ]
    c.fill_poly(body, CP['st_m'])
    c.fill_poly([(lx(sx - 16), ly(sy + 7)), (lx(sx - 8), ly(sy)), (lx(hx - 7), ly(hy + 2)), (lx(hx - 14), ly(hy + 3))], CP['st_d'])
    c.fill_poly([(lx(sx - 4), ly(sy - 2)), (lx(sx + 6), ly(sy - 2)), (lx(hx + 4), ly(hy - 8)), (lx(hx - 2), ly(hy - 8))], CP['sh_l'])
    c.fill_poly([(lx(sx - 7), ly(sy - 1)), (lx(sx - 3), ly(sy)), (lx(hx - 2), ly(hy - 6)), (lx(sx - 8), ly(sy + 14))], CP['st_l'])
    c.fill_poly([(lx(sx + 5), ly(sy)), (lx(sx + 9), ly(sy - 1)), (lx(sx + 11), ly(sy + 14)), (lx(hx + 3), ly(hy - 6))], CP['st_ll'])

    # Curved left arm (reaching gently to lap — NO pipe!)
    _curved_limb(c, [(lx(sx - 14), ly(sy + 5)), (lx(sx - 20), ly(sy + 21)), (lx(sx - 2), ly(hy - 4))],
                 [9.0, 7.8, 6.4], CP['st_dd'], CP['st_d'], CP['st_m'])
    _draw_sculpted_hand(c, lx(sx), ly(hy - 4), mode='lap', right_side=True)

    # Curved right arm reaching out to catch armrest scroll!
    _curved_limb(c, [(lx(sx + 13), ly(sy + 5)), (lx(118), ly(sy + 14)), (lx(127), ly(187))],
                 [9.0, 7.8, 6.4], CP['st_d'], CP['st_l'], CP['st_hi'])
    _draw_sculpted_hand(c, lx(129), ly(188), mode='draped', right_side=True)

    # Visible sculpted neck connecting cleanly into open collar
    c.fill_poly([(lx(sx - 2), ly(sy - 5)), (lx(sx + 4), ly(sy - 5)),
                 (lx(sx + 4), ly(sy + 1)), (lx(sx - 2), ly(sy + 1))], CP['sk_m'])
    c.rect(lx(sx - 2), ly(sy - 5), lx(sx), ly(sy + 1), CP['sk_d'])
    # Detailed `refface.png` head raised cleanly above visible neck (blink softly on frame 4!)
    from refface_head import build_refface_heads
    rf_nat = build_refface_heads()['native']['blink' if step_idx == 4 else 'idle']
    c.alpha_composite(rf_nat, lx(sx + 1) - 10, ly(sy - 29))
    add_pixel_outline(c, CP['out'], diagonal=False)
    return c


def build_sprite_sheets():
    seated = _build_seated_layers()
    walk_frames = [draw_walk_frame(i, 8) for i in range(8)]
    walk_sheet = PixelCanvas(52 * 8, 122)
    for i, wf in enumerate(walk_frames):
        walk_sheet.alpha_composite(wf, i * 52, 0)

    sit_frames = [draw_sit_transition_frame(i, seated['sitting_full']) for i in range(6)]
    sit_sheet = PixelCanvas(100 * 6, 124)
    for i, sf in enumerate(sit_frames):
        sit_sheet.alpha_composite(sf, i * 100, 0)

    stand_front = draw_standing_front()
    side_idle = draw_walk_frame(0, 8)

    anchor = {
        'room_x': 58,
        'room_y': 134,
        'width': 100,
        'height': 124,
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
