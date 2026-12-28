"""Dedicated high-detail pixel-art fullscreen vintage CRT silver bezel frame (480x270, exact 16:9 inner screen)."""

import math
from palette import PixelCanvas, PAL, BAYER4, hex_rgb, rgba, hash2

# Exact 16:9 inner presentation viewport: 416 x 234 (centered on 480 x 270!)
TV_FS_SCREEN = {'x': 32, 'y': 18, 'width': 416, 'height': 234, 'aspect_ratio': '16:9'}


def draw_tv_fullscreen_frame(c: PixelCanvas):
    """
    Lush, museum-grade illustrated antique walnut + brushed pewter-silver CRT frame
    surrounding an exact 416x234 (16:9) transparent screen cutout!
    """
    W, H = c.w, c.h
    sx0, sy0 = TV_FS_SCREEN['x'], TV_FS_SCREEN['y']
    sw, sh = TV_FS_SCREEN['width'], TV_FS_SCREEN['height']
    sx1, sy1 = sx0 + sw, sy0 + sh  # (448, 252)

    # Rich antique pewter-silver metallic ramp (harmonized with main room TV)
    bz_dd = hex_rgb('#1d1e1b')
    bz_d  = hex_rgb('#3a3b35')
    bz_m  = hex_rgb('#5f6057')
    bz_l  = hex_rgb('#8a897c')
    bz_hi = hex_rgb('#b8b5a2')
    bz_sp = hex_rgb('#e0dbc6')

    # 1. Outer deep walnut wood-grain cabinet border (0..12px around entire edge)
    wal_thick = 11
    for y in range(H):
        for x in range(W):
            if sx0 - 4 <= x < sx1 + 4 and sy0 - 4 <= y < sy1 + 4:
                continue
            dx = min(x, W - 1 - x)
            dy = min(y, H - 1 - y)
            edge = min(dx, dy)
            if edge >= wal_thick + 11:
                continue
            if edge <= wal_thick - 1:
                # Subtle horizontal/vertical mitered walnut grain
                grain = math.sin(x * 0.08 + y * 0.45) * 0.5 + 0.5 if dy <= dx else math.sin(y * 0.08 + x * 0.45) * 0.5 + 0.5
                if edge == 0:
                    col = PAL['wal_dd']
                elif edge == 1:
                    col = PAL['wal_whi'] if (y < 6 or x < 6) else PAL['wal_d']
                elif edge == wal_thick - 1:
                    col = PAL['ink']
                else:
                    col = PAL['tv_wl'] if grain > 0.72 else (PAL['tv_wd'] if grain < 0.24 else PAL['tv_wm'])
                # Crisp 45-degree miter corner seam lines
                if abs(x - y) <= 0 and (x < 32 or x > W - 32):
                    col = PAL['ink']
                if abs((W - 1 - x) - y) <= 0 and (y < 32 or y > H - 32):
                    col = PAL['ink']
                c.px(x, y, col)

    # 2. Gorgeous sculpted brushed antique pewter-silver metallic frame (x: 11..469, y: 11..259)
    fx0, fy0, fx1, fy1 = 11, 11, W - 11, H - 11
    # Inner screen corner rounding radius = 10px for authentic vintage CRT feel
    def in_screen_cutout(px, py):
        if not (sx0 <= px < sx1 and sy0 <= py < sy1):
            return False
        # Gentle rounded CRT corners (r=10)
        cx_r = max(sx0 + 10, min(sx1 - 11, px))
        cy_r = max(sy0 + 10, min(sy1 - 11, py))
        return (px - cx_r) ** 2 + (py - cy_r) ** 2 <= 100

    for y in range(fy0, fy1):
        for x in range(fx0, fx1):
            # Inside inner screen glass cutout -> leave transparent (overlay draws glass/slides!)
            if sx0 + 2 <= x < sx1 - 2 and sy0 + 2 <= y < sy1 - 2:
                cx_r = max(sx0 + 10, min(sx1 - 11, x))
                cy_r = max(sy0 + 10, min(sy1 - 11, y))
                if (x - cx_r) ** 2 + (y - cy_r) ** 2 <= 100:
                    continue

            # Distance from outer silver rim & inner glass lip
            d_out = min(x - fx0, fx1 - 1 - x, y - fy0, fy1 - 1 - y)
            top_left = (y - fy0 < 30 and x < W - 40) or (x - fx0 < 30 and y < H - 40)
            ny = (y - fy0) / float(fy1 - fy0)
            nx = (x - fx0) / float(fx1 - fx0)

            # Beveled outer metallic molding step
            if d_out == 0:
                col = bz_dd
            elif d_out == 1:
                col = bz_sp if (y == fy0 + 1 or x == fx0 + 1) else bz_d
            elif d_out == 2:
                col = bz_hi if (y == fy0 + 2 or x == fx0 + 2) else bz_m
            elif d_out == 3:
                col = bz_d
            else:
                # Brushed metallic satin sheen sweeping diagonally top-left -> bottom-right
                brush = math.sin(x * 0.14 + y * 0.04) * 0.06 + (hash2(x // 2, y, 401) - 0.5) * 0.08
                sheen = 0.62 - nx * 0.24 - ny * 0.26 + brush
                # Slight bevel highlight around inner frame slope facing the room light
                d_in_top = abs(y - sy0)
                d_in_bot = abs(y - (sy1 - 1))
                d_in_l = abs(x - sx0)
                d_in_r = abs(x - (sx1 - 1))
                if y >= sy1 - 2 and sx0 - 4 <= x <= sx1 + 4:
                    sheen += 0.26  # catches light on lower inner silver sill!
                elif x >= sx1 - 2 and sy0 - 4 <= y <= sy1 + 4:
                    sheen += 0.16
                elif y <= sy0 + 1 or x <= sx0 + 1:
                    sheen -= 0.36  # recessed shadow overhang along top-left lip!
                b = BAYER4[y & 3, x & 3]
                if sheen < 0.22 + b * 0.06: col = bz_dd
                elif sheen < 0.36 + b * 0.06: col = bz_d
                elif sheen < 0.52 + b * 0.06: col = bz_m
                elif sheen < 0.68 + b * 0.06: col = bz_l
                elif sheen < 0.84 + b * 0.06: col = bz_hi
                else: col = bz_sp

            # Deep thin rubber gasket ring directly hugging the CRT glass edge
            if sx0 - 2 <= x < sx1 + 2 and sy0 - 2 <= y < sy1 + 2:
                cx_r = max(sx0 + 10, min(sx1 - 11, x))
                cy_r = max(sy0 + 10, min(sy1 - 11, y))
                d_g = math.hypot(x - cx_r, y - cy_r)
                if 10.0 < d_g <= 12.2:
                    col = hex_rgb('#141513')
                elif 12.2 < d_g <= 13.4:
                    col = bz_sp if (y > sy0 + sh // 2 or x > sx0 + sw // 2) else bz_d

            c.px(x, y, col)

    # 3. Crisp corner chamfer rivets / vintage slotted brass-pewter screws!
    screws = [(21, 21), (W - 22, 21), (21, H - 22), (W - 22, H - 22)]
    for scx, scy in screws:
        c.fill_ellipse(scx, scy, 3.2, 3.2, bz_dd)
        c.fill_ellipse(scx, scy, 2.4, 2.4, bz_hi)
        c.px(scx - 1, scy - 1, bz_sp)
        # Diagonal machined screw slot
        c.line(scx - 1, scy - 1, scx + 1, scy + 1, bz_dd)

    # 4. Subtle decorative embossed vertical pinstripe grooves near left/right outer bezels
    for gx in (19, W - 20):
        c.rect(gx, 34, gx + 1, H - 34, bz_d)
        c.rect(gx + 1, 34, gx + 2, H - 34, bz_hi)

    # 5. Engraved vintage bottom-center antique brass nameplate plaque!
    px0, py0, px1, py1 = 210, 253, 270, 260
    c.rect(px0 - 1, py0 - 1, px1 + 1, py1 + 1, bz_dd)
    c.rect(px0, py0, px1, py1, PAL['brass_d'])
    c.rect(px0 + 1, py0 + 1, px1 - 1, py1 - 1, PAL['brass_l'])
    c.rect(px0 + 1, py0 + 1, px1 - 1, py0 + 2, PAL['brass_spec'])
    # Tiny engraved brand dashes & rivets
    for dx in range(px0 + 6, px1 - 6, 4):
        c.rect(dx, py0 + 3, dx + 2, py0 + 4, PAL['brass_d'])
    c.px(px0 + 2, py0 + 3, bz_dd)
    c.px(px1 - 3, py0 + 3, bz_dd)

    # 6. Tiny glowing-ready power LED bezel socket (bottom-right frame)
    lx_p, ly_p = 426, 255
    c.rect(lx_p - 1, ly_p - 1, lx_p + 3, ly_p + 3, bz_dd)
    c.rect(lx_p, ly_p, lx_p + 2, ly_p + 2, hex_rgb('#6e2014'))

    # 7. Subtle curved upper-left CRT glass sheen baked transparently over screen edges (very light!)
    for y in range(sy0, sy1):
        for x in range(sx0, sx1):
            cx_r = max(sx0 + 10, min(sx1 - 11, x))
            cy_r = max(sy0 + 10, min(sy1 - 11, y))
            d_c = math.hypot(x - cx_r, y - cy_r)
            if d_c > 10.0:
                continue
            # Soft dark inner glass vignette right along curved glass edge
            nx = (x + 0.5 - sx0) / float(sw) * 2.0 - 1.0
            ny = (y + 0.5 - sy0) / float(sh) * 2.0 - 1.0
            edge_v = max(abs(nx), abs(ny))
            if edge_v > 0.88:
                a = int(min(130, ((edge_v - 0.88) / 0.12) ** 1.6 * 130))
                c.px(x, y, rgba(14, 16, 14, a))


def draw_tv_fullscreen_glass_bg(c: PixelCanvas):
    """Default sleek unlit convex sage-grey CRT glass background for TV Off inside fullscreen bezel."""
    sx0, sy0 = TV_FS_SCREEN['x'], TV_FS_SCREEN['y']
    sw, sh = TV_FS_SCREEN['width'], TV_FS_SCREEN['height']
    crt_ramp = [
        hex_rgb('#2b302c'), hex_rgb('#3c423d'), hex_rgb('#4d544d'),
        hex_rgb('#5f665d'), hex_rgb('#70766c'), hex_rgb('#80867a'),
        hex_rgb('#949a8d'), hex_rgb('#b8beb0'),
    ]
    for ry in range(sh):
        for rx in range(sw):
            nx = (rx + 0.5) / (sw * 0.5) - 1.0
            ny = (ry + 0.5) / (sh * 0.5) - 1.0
            d_cen = math.sqrt((nx + 0.12) ** 2 * 0.42 + (ny + 0.16) ** 2 * 0.65)
            lum = 0.72 - d_cen * 0.36
            if nx < -0.10 and ny < 0.25:
                cd = math.hypot((nx + 0.10) * 1.02, (ny + 0.04) * 1.06)
                if 0.72 < cd < 0.90:
                    band = 1.0 - abs(cd - 0.81) / 0.09
                    diag = (-0.58 - (nx + ny))
                    fade = max(0.0, min(1.0, diag / 0.42)) * max(0.0, min(1.0, (-0.18 - nx) / 0.34)) * max(0.0, min(1.0, (0.18 - ny) / 0.26))
                    lum += (band ** 1.45) * fade * 0.40
            if (sy0 + ry) % 2 == 0:
                lum -= 0.02
            pos = max(0.0, min(1.0, lum)) * (len(crt_ramp) - 1)
            idx = min(len(crt_ramp) - 2, int(pos))
            b = BAYER4[(sy0 + ry) & 3, (sx0 + rx) & 3]
            c.px(sx0 + rx, sy0 + ry, crt_ramp[idx + 1] if (pos - idx) > b else crt_ramp[idx])
