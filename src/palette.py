"""Unified pixel-art palette, dithering, and crisp drawing primitives (no anti-aliasing)."""

import math
import numpy as np
from PIL import Image

W, H = 480, 270

# 4x4 Bayer ordered dithering matrix normalized to [0, 1)
BAYER4 = np.array([
    [ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],
], dtype=np.float32) / 16.0


def hex_rgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def rgba(r, g, b, a=255):
    return (max(0, min(255, int(r))), max(0, min(255, int(g))),
            max(0, min(255, int(b))), max(0, min(255, int(a))))


def lerp_col(c1, c2, t):
    t = max(0.0, min(1.0, float(t)))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
        int(round(c1[3] + (c2[3] - c1[3]) * t)),
    )


def hash2(x, y, seed=0):
    n = (int(x) * 374761393 + int(y) * 668265263 + int(seed) * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / float(0x1000000)


# Curated antique Victorian study palette — hue-shifted shadows (cool plum/brown)
# and warm amber/ivory highlights for cohesive museum-grade pixel art.
PAL = {
    # Deep outlines & recesses
    'ink':        hex_rgb('#12090a'),
    'shadow':     hex_rgb('#1c0d0d'),
    'soot':       hex_rgb('#0f0a0a'),

    # Upper frieze plaster & chimney stone
    'frieze_d':   hex_rgb('#3a2c24'),
    'frieze_m':   hex_rgb('#534237'),
    'frieze_l':   hex_rgb('#685546'),
    'stone_dd':   hex_rgb('#33251e'),
    'stone_d':    hex_rgb('#4a392e'),
    'stone_m':    hex_rgb('#6b5542'),
    'stone_l':    hex_rgb('#866d54'),
    'stone_ll':   hex_rgb('#a18669'),
    'stone_hi':   hex_rgb('#bda282'),

    # Dark walnut / mahogany paneling & furniture
    'wal_dd':     hex_rgb('#1b0d09'),
    'wal_d':      hex_rgb('#2b150d'),
    'wal_m':      hex_rgb('#442113'),
    'wal_l':      hex_rgb('#5c2e1b'),
    'wal_ll':     hex_rgb('#764026'),
    'wal_hi':     hex_rgb('#945735'),

    # Rich reddish mahogany (bookcase, pedestal)
    'mah_dd':     hex_rgb('#1a0909'),
    'mah_d':      hex_rgb('#2d100e'),
    'mah_m':      hex_rgb('#4b1c15'),
    'mah_l':      hex_rgb('#69281d'),
    'mah_hi':     hex_rgb('#893a29'),

    # Honey oak floorboards
    'oak_dd':     hex_rgb('#2d150b'),
    'oak_d':      hex_rgb('#462411'),
    'oak_m':      hex_rgb('#66391b'),
    'oak_l':      hex_rgb('#854f27'),
    'oak_ll':     hex_rgb('#a66a35'),
    'oak_hi':     hex_rgb('#c88a4a'),

    # Bricks & mortar
    'mortar_d':   hex_rgb('#4a3c32'),
    'mortar_m':   hex_rgb('#78685a'),
    'mortar_l':   hex_rgb('#998876'),
    'brk_dd':     hex_rgb('#2d130e'),
    'brk_d':      hex_rgb('#4f1f16'),
    'brk_m':      hex_rgb('#763222'),
    'brk_l':      hex_rgb('#99462d'),
    'brk_hi':     hex_rgb('#ba603c'),
    'brk_warm':   hex_rgb('#cf7a46'),

    # Antique brass / gold
    'brass_d':    hex_rgb('#453214'),
    'brass_m':    hex_rgb('#7b5b24'),
    'brass_l':    hex_rgb('#b38b3b'),
    'brass_hi':   hex_rgb('#e6c46a'),
    'brass_spec': hex_rgb('#fff0b3'),

    # Curtain brocade (rust / terracotta / gold)
    'cur_dd':     hex_rgb('#260b07'),
    'cur_d':      hex_rgb('#4a170c'),
    'cur_m':      hex_rgb('#7a2d18'),
    'cur_l':      hex_rgb('#a64522'),
    'cur_hi':     hex_rgb('#c96a38'),
    'cur_gold':   hex_rgb('#d49a4e'),

    # Slate stone urn
    'urn_dd':     hex_rgb('#141416'),
    'urn_d':      hex_rgb('#242628'),
    'urn_m':      hex_rgb('#3a3e40'),
    'urn_l':      hex_rgb('#53595a'),
    'urn_hi':     hex_rgb('#707778'),
    'urn_spec':   hex_rgb('#929a98'),

    # Marble bust
    'mar_d':      hex_rgb('#5a5b61'),
    'mar_m':      hex_rgb('#8b8d94'),
    'mar_l':      hex_rgb('#bbbdc2'),
    'mar_hi':     hex_rgb('#e5e6e8'),

    # Tiffany chandelier stained glass
    'tif_lead':   hex_rgb('#1c180c'),
    'tif_od':     hex_rgb('#2b290c'),
    'tif_om':     hex_rgb('#4c4a16'),
    'tif_ol':     hex_rgb('#757126'),
    'tif_g':      hex_rgb('#9b9637'),
    'tif_am':     hex_rgb('#c99f36'),
    'tif_hi':     hex_rgb('#f0d878'),
    'tif_glow':   hex_rgb('#fff4b8'),

    # CRT Television cabinet & metallic bezel & glass
    'tv_wd':      hex_rgb('#2e1e12'),
    'tv_wm':      hex_rgb('#4d3522'),
    'tv_wl':      hex_rgb('#6e4e34'),
    'tv_whi':     hex_rgb('#8f6b4b'),
    'bz_dd':      hex_rgb('#242624'),
    'bz_d':       hex_rgb('#444842'),
    'bz_m':       hex_rgb('#686d64'),
    'bz_l':       hex_rgb('#8e9286'),
    'bz_hi':      hex_rgb('#b8baa9'),
    'bz_spec':    hex_rgb('#dcdcc8'),
    'crt_dd':     hex_rgb('#262b28'),
    'crt_d':      hex_rgb('#3f4641'),
    'crt_m':      hex_rgb('#5b625a'),
    'crt_l':      hex_rgb('#70776d'),
    'crt_ll':     hex_rgb('#858c81'),
    'crt_glint':  hex_rgb('#b5bcb0'),
    'crt_spec':   hex_rgb('#dde2d6'),

    # Wingback armchair oxblood velvet/leather
    'chr_dd':     hex_rgb('#160508'),
    'chr_d':      hex_rgb('#2e0910'),
    'chr_m':      hex_rgb('#4f111c'),
    'chr_l':      hex_rgb('#701b29'),
    'chr_ll':     hex_rgb('#912938'),
    'chr_hi':     hex_rgb('#b3424d'),

    # Plaid throw blanket
    'pld_dk':     hex_rgb('#2f3542'),
    'pld_bl':     hex_rgb('#506278'),
    'pld_lb':     hex_rgb('#788ca0'),
    'pld_gy':     hex_rgb('#989ba1'),
    'pld_cr':     hex_rgb('#cfc6bd'),
    'pld_rs':     hex_rgb('#8c626d'),

    # Persian rug
    'rug_dd':     hex_rgb('#2a0b0b'),
    'rug_d':      hex_rgb('#4e1513'),
    'rug_r':      hex_rgb('#7c241b'),
    'rug_rl':     hex_rgb('#a43a25'),
    'rug_gd':     hex_rgb('#1d331f'),
    'rug_g':      hex_rgb('#345430'),
    'rug_gl':     hex_rgb('#567a44'),
    'rug_au':     hex_rgb('#b3873a'),
    'rug_cr':     hex_rgb('#d8c49e'),
    'rug_fr':     hex_rgb('#dfd0b3'),
    'rug_frd':    hex_rgb('#9c8a6c'),

    # Vintage globe
    'glb_od':     hex_rgb('#1d4460'),
    'glb_om':     hex_rgb('#2e6c8e'),
    'glb_ol':     hex_rgb('#539ab8'),
    'glb_hi':     hex_rgb('#99cfe0'),
    'glb_ld':     hex_rgb('#345e32'),
    'glb_lm':     hex_rgb('#5c8d45'),
    'glb_ll':     hex_rgb('#9ab059'),
    'glb_tan':    hex_rgb('#bfa05f'),

    # Fire & embers
    'emb_d':      hex_rgb('#3b0e06'),
    'emb_m':      hex_rgb('#8c2008'),
    'emb_l':      hex_rgb('#de4a0d'),
    'emb_hi':     hex_rgb('#ff9d2e'),
    'emb_w':      hex_rgb('#ffe88a'),

    # Wrought iron
    'iron_dd':    hex_rgb('#0e0d0e'),
    'iron_d':     hex_rgb('#1d1b1d'),
    'iron_m':     hex_rgb('#343033'),
    'iron_l':     hex_rgb('#524c4f'),
    'iron_hi':    hex_rgb('#787070'),
}


class PixelCanvas:
    """Fast RGBA pixel buffer with crisp integer-only drawing helpers."""

    def __init__(self, w=W, h=H):
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x, y, col):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            if col[3] == 255:
                self.buf[iy, ix] = col
            elif col[3] > 0:
                a = col[3] / 255.0
                dst = self.buf[iy, ix]
                da = dst[3] / 255.0
                oa = a + da * (1.0 - a)
                if oa > 0:
                    self.buf[iy, ix, 0] = int((col[0] * a + dst[0] * da * (1.0 - a)) / oa)
                    self.buf[iy, ix, 1] = int((col[1] * a + dst[1] * da * (1.0 - a)) / oa)
                    self.buf[iy, ix, 2] = int((col[2] * a + dst[2] * da * (1.0 - a)) / oa)
                    self.buf[iy, ix, 3] = int(oa * 255)

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return tuple(int(v) for v in self.buf[iy, ix])
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, col):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        if col[3] == 255:
            self.buf[y0:y1, x0:x1] = col
        elif col[3] > 0:
            a = col[3] / 255.0
            dst = self.buf[y0:y1, x0:x1].astype(np.float32)
            da = dst[..., 3:4] / 255.0
            oa = a + da * (1.0 - a)
            safe_oa = np.where(oa > 1e-6, oa, 1.0)
            rgb = (np.array(col[:3], dtype=np.float32) * a + dst[..., :3] * da * (1.0 - a)) / safe_oa
            self.buf[y0:y1, x0:x1, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
            self.buf[y0:y1, x0:x1, 3:4] = np.clip(oa * 255, 0, 255).astype(np.uint8)

    def rect_outline(self, x0, y0, x1, y1, col):
        self.rect(x0, y0, x1, y0 + 1, col)
        self.rect(x0, y1 - 1, x1, y1, col)
        self.rect(x0, y0, x0 + 1, y1, col)
        self.rect(x1 - 1, y0, x1, y1, col)

    def dither_rect(self, x0, y0, x1, y1, c_top, c_bot, vertical=True, quant=None):
        """Fill rect with Bayer 4x4 ordered dither gradient."""
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        for y in range(y0, y1):
            for x in range(x0, x1):
                if vertical:
                    t = (y - y0) / max(1, (y1 - y0 - 1))
                else:
                    t = (x - x0) / max(1, (x1 - x0 - 1))
                b = BAYER4[y & 3, x & 3]
                if quant is not None and len(quant) >= 2:
                    pos = t * (len(quant) - 1)
                    i = min(len(quant) - 2, int(pos))
                    frac = pos - i
                    col = quant[i + 1] if frac > b else quant[i]
                else:
                    col = c_bot if t > b else c_top
                self.px(x, y, col)

    def ramp_rect(self, x0, y0, x1, y1, stops, vertical=True):
        self.dither_rect(x0, y0, x1, y1, stops[0], stops[-1], vertical=vertical, quant=stops)

    def line(self, x0, y0, x1, y1, col):
        """Bresenham integer line."""
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_ellipse(self, cx, cy, rx, ry, col):
        x0, x1 = max(0, int(math.floor(cx - rx))), min(self.w, int(math.ceil(cx + rx + 1)))
        y0, y1 = max(0, int(math.floor(cy - ry))), min(self.h, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1):
            for x in range(x0, x1):
                nx = (x + 0.5 - cx) / max(0.5, rx)
                ny = (y + 0.5 - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def fill_poly(self, pts, col):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        ymin = max(0, int(math.floor(min(ys))))
        ymax = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.floor(xs[k])))
                xb = min(self.w, int(math.ceil(xs[k + 1])))
                for x in range(xa, xb):
                    self.px(x, y, col)

    def rounded_rect_mask(self, x0, y0, x1, y1, r):
        mask = np.zeros((y1 - y0, x1 - x0), dtype=bool)
        for y in range(y1 - y0):
            for x in range(x1 - x0):
                px, py = x + 0.5, y + 0.5
                w, h = x1 - x0, y1 - y0
                cx = max(r, min(w - r, px))
                cy = max(r, min(h - r, py))
                if (px - cx) ** 2 + (py - cy) ** 2 <= r * r:
                    mask[y, x] = True
        return mask

    def stamp_map(self, x0, y0, rows, cmap, flip_x=False):
        """Stamp an ASCII pixel-art bitmap using a dict mapping char -> RGBA."""
        for dy, row in enumerate(rows):
            if flip_x:
                row = row[::-1]
            for dx, ch in enumerate(row):
                if ch in cmap and cmap[ch] is not None:
                    self.px(x0 + dx, y0 + dy, cmap[ch])

    def alpha_composite(self, other, ox=0, oy=0):
        """Alpha composite another PixelCanvas onto self at (ox, oy)."""
        sx0 = max(0, -ox)
        sy0 = max(0, -oy)
        dx0 = max(0, ox)
        dy0 = max(0, oy)
        cw = min(other.w - sx0, self.w - dx0)
        ch = min(other.h - sy0, self.h - dy0)
        if cw <= 0 or ch <= 0:
            return
        src = other.buf[sy0:sy0 + ch, sx0:sx0 + cw].astype(np.float32)
        dst = self.buf[dy0:dy0 + ch, dx0:dx0 + cw].astype(np.float32)
        sa = src[..., 3:4] / 255.0
        da = dst[..., 3:4] / 255.0
        oa = sa + da * (1.0 - sa)
        safe = np.where(oa > 1e-6, oa, 1.0)
        rgb = (src[..., :3] * sa + dst[..., :3] * da * (1.0 - sa)) / safe
        self.buf[dy0:dy0 + ch, dx0:dx0 + cw, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        self.buf[dy0:dy0 + ch, dx0:dx0 + cw, 3:4] = np.clip(oa * 255, 0, 255).astype(np.uint8)

    def add_glow_radial(self, cx, cy, rx, ry, col, strength=0.35, dither=False):
        """Warm additive pixel glow (optionally Bayer-dithered for retro feel)."""
        x0, x1 = max(0, int(cx - rx)), min(self.w, int(cx + rx + 1))
        y0, y1 = max(0, int(cy - ry)), min(self.h, int(cy + ry + 1))
        for y in range(y0, y1):
            for x in range(x0, x1):
                if self.buf[y, x, 3] == 0:
                    continue
                nx = (x + 0.5 - cx) / rx
                ny = (y + 0.5 - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 < 1.0:
                    f = (1.0 - d2) ** 1.6 * strength
                    if dither:
                        # Quantize glow subtly to keep pixel art crispness
                        b = BAYER4[y & 3, x & 3]
                        f = math.floor(f * 5.0 + b) / 5.0
                    self.buf[y, x, 0] = min(255, int(self.buf[y, x, 0] + col[0] * f))
                    self.buf[y, x, 1] = min(255, int(self.buf[y, x, 1] + col[1] * f))
                    self.buf[y, x, 2] = min(255, int(self.buf[y, x, 2] + col[2] * f))

    def to_image(self):
        return Image.fromarray(self.buf, mode='RGBA')

    def save(self, path):
        self.to_image().save(path)


def add_pixel_outline(canvas, col=(18, 9, 10, 255), diagonal=False):
    """Apply crisp 1px outer silhouette outline to a transparent sprite canvas."""
    alpha = canvas.buf[..., 3]
    out = canvas.buf.copy()
    h, w = alpha.shape
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if diagonal:
        dirs += [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    for y in range(h):
        for x in range(w):
            if alpha[y, x] == 0:
                for dx, dy in dirs:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and alpha[ny, nx] > 128:
                        out[y, x] = col
                        break
    canvas.buf = out
