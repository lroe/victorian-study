"""
Cleanly extract and build expression variants from `refface.png` (exact 64x64 pixel grid).
Produces:
- High-detail 40x52 transparent RGBA portrait heads (idle, smile, blink, talk1, talk2)
  for crisp close-up rendering in `Avatar + Fire` mode (zero background, locked brows!).
- Crisp matching 22x27 native room-scale heads with sharp white eye-glints, curled mustache tips,
  dithered golden-honey hair & rose lower lip for `Main Room` and `Walk / Sit` transitions!
"""

import os
from collections import deque
import numpy as np
from PIL import Image
from palette import PixelCanvas, hex_rgb, rgba

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFFACE_PATH = os.path.join(ROOT, 'refface.png')


def _is_outline(rgb):
    """Detect the crisp dark ink silhouette outline enclosing the head (not maroon chair bg!)."""
    r, g, b = int(rgb[0]), int(rgb[1]), int(rgb[2])
    return max(r, g, b) < 38


def _is_maroon_bg(rgb):
    """Detect the dark burgundy armchair background behind the right side of the head."""
    r, g, b = int(rgb[0]), int(rgb[1]), int(rgb[2])
    return (r < 115 and g < 32 and b < 58 and r > g * 2.1) or (max(r, g, b) < 42 and r > b + 6 and g < 18)


def _is_hair_skin_or_stache(rgb):
    r, g, b = int(rgb[0]), int(rgb[1]), int(rgb[2])
    # Warm golden hair / peach skin
    if r > 145 and g > 85 and r > b + 24:
        return True
    # Rich brown hair roots
    if r > 80 and g > 44 and b < 42 and r > b + 35:
        return True
    # Warm chestnut/espresso handlebar mustache
    if 46 <= r <= 140 and 16 <= g <= 75 and b <= 40 and r > g * 1.45 and g >= b:
        return True
    return False


def _extract_clean_40x52():
    """Sample exact 64x64 grid centers from refface.png and cleanly isolate head silhouette."""
    rf = Image.open(REFFACE_PATH).convert('RGB')
    arr = np.array(rf)
    cells = arr[8::16, 8::16]        # Exact (64, 64, 3) pixel-art cell grid
    sub = cells[4:56, 12:52].copy()   # (52, 40, 3) tight head+neck box
    H, W, _ = sub.shape

    # 1. Mark all obvious background pixels via flood fill starting at borders
    bg = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if not _is_hair_skin_or_stache(sub[y, x]) and not bg[y, x]:
                bg[y, x] = True
                q.append((x, y))
    for y in range(H):
        for x in (0, W - 1):
            if not _is_hair_skin_or_stache(sub[y, x]) and not bg[y, x]:
                bg[y, x] = True
                q.append((x, y))

    # Flood through sky/plaid/bookshelf/maroon chair pixels right up to hair/skin/mustache!
    # Keep a 1px dark outline ring right outside the head (re-added cleanly afterwards).
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < W and 0 <= ny < H and not bg[ny, nx]:
                rgb = sub[ny, nx]
                # Allow flooding through maroon bg, grey/blue plaid, bookshelf, and border dark outlines
                # Stop ONLY at interior warm hair/skin/mustache!
                if _is_hair_skin_or_stache(rgb):
                    continue
                # Stop at pure-black eyes/nostrils/mouth interior (only reachable if border leaks; safe guard)
                if 10 <= nx <= 32 and 12 <= ny <= 46 and max(rgb) < 40:
                    continue
                bg[ny, nx] = True
                q.append((nx, ny))

    # 2. Explicitly drop any remaining maroon chair pixels on the right edge (x >= 28)
    for y in range(H):
        for x in range(28, W):
            if not bg[y, x] and _is_maroon_bg(sub[y, x]):
                bg[y, x] = True

    # 3. Clean white shirt collar slivers at bottom corners
    for y in range(46, H):
        for x in range(0, 12):
            r, g, b = int(sub[y, x, 0]), int(sub[y, x, 1]), int(sub[y, x, 2])
            if r > 175 and g > 175 and b > 165:
                bg[y, x] = True
        for x in range(28, W):
            bg[y, x] = True
    bg[49:, :] = True

    # 4. Build pure foreground head canvas (keep only largest connected component)
    fg = ~bg
    seen = np.zeros((H, W), dtype=bool)
    best = []
    for y in range(H):
        for x in range(W):
            if fg[y, x] and not seen[y, x]:
                comp = []
                dq = deque([(x, y)])
                seen[y, x] = True
                while dq:
                    px, py = dq.popleft()
                    comp.append((px, py))
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = px + dx, py + dy
                        if 0 <= nx < W and 0 <= ny < H and fg[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            dq.append((nx, ny))
                if len(comp) > len(best):
                    best = comp
    keep = np.zeros((H, W), dtype=bool)
    for px, py in best:
        keep[py, px] = True

    # Erase leftover old diagonal neck stump below left ear (y>=42, x<=10) & tiny speck at (x<=6, y=35..41)
    # so the sculpted jawline sits cleanly atop our centered neck!
    for y in range(42, H):
        for x in range(0, 11):
            if y >= 44 or x <= 8:
                keep[y, x] = False
    keep[37:41, :6] = False
    keep[43:48, :10] = False

    out = np.zeros((H, W, 4), dtype=np.uint8)
    for y in range(H):
        for x in range(W):
            if keep[y, x]:
                out[y, x, :3] = sub[y, x]
                out[y, x, 3] = 255

    # Cleanly remove any tiny single-pixel stray speck floating near left ear/mustache
    # Re-keep strictly largest connected component after trimming neck stump
    seen2 = np.zeros((H, W), dtype=bool)
    best2 = []
    for y in range(H):
        for x in range(W):
            if out[y, x, 3] > 0 and not seen2[y, x]:
                comp = []
                dq = deque([(x, y)])
                seen2[y, x] = True
                while dq:
                    px, py = dq.popleft()
                    comp.append((px, py))
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = px + dx, py + dy
                        if 0 <= nx < W and 0 <= ny < H and out[ny, nx, 3] > 0 and not seen2[ny, nx]:
                            seen2[ny, nx] = True
                            dq.append((nx, ny))
                if len(comp) > len(best2):
                    best2 = comp
    keep2 = np.zeros((H, W), dtype=bool)
    for px, py in best2:
        keep2[py, px] = True
    out[~keep2, 3] = 0

    # 5. Add a crisp 1px dark espresso outline around the pure isolated head silhouette!
    #    (Leave bottom neck row y>=48 open so the neck tucks smoothly inside the shirt collar!)
    outline_col = (24, 9, 7, 255)
    outlined = out.copy()
    for y in range(H - 1):
        for x in range(W):
            if out[y, x, 3] == 0 and y < 48:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and out[ny, nx, 3] > 0:
                        outlined[y, x] = outline_col
                        break

    # Erase only the bottom-most horizontal jaw outline sitting over neck skin (y=47..48, x=15..28)
    for y in (47, 48):
        for x in range(15, 29):
            if np.all(outlined[y, x] == outline_col):
                outlined[y, x] = (200, 104, 56, 255)
    outlined[49:, :, 3] = 0
    return outlined


def _make_hd_expressions(base_rgba):
    """Build 5 crisp expression frames strictly on the exact 40x52 grid (brows 100% locked!)."""
    out = {}
    out['idle'] = base_rgba.copy()

    # Exact colors sampled from refface.png
    skin_m = (240, 160, 96, 255)
    skin_d = (200, 104, 56, 255)
    skin_sh = (152, 64, 40, 255)
    lip_l = (224, 128, 120, 255)
    lip_d = (160, 64, 56, 255)
    ink = (36, 12, 8, 255)
    teeth = (242, 236, 224, 255)
    tongue = (178, 72, 64, 255)

    # 1. Smile: warmer subtle upward lip curl directly beneath mustache (brows untouched!)
    sm = base_rgba.copy()
    for x in range(19, 27):
        sm[41, x] = lip_l
    sm[42, 20:26] = lip_d
    sm[41, 19] = lip_d
    sm[41, 26] = lip_d
    out['smile'] = sm

    # 2. Blink: calm closed eyelids replacing exact eye rows (y: 26..28)
    bl = base_rgba.copy()
    # Left eye cavity (x: 13..20, y: 25..29)
    for y in range(25, 29):
        for x in range(13, 20):
            if y < 27:
                bl[y, x] = skin_m
            elif y == 27:
                bl[y, x] = ink
            else:
                bl[y, x] = skin_d
    # Right eye cavity (x: 27..33, y: 25..29)
    for y in range(25, 29):
        for x in range(27, 33):
            if y < 27:
                bl[y, x] = skin_m
            elif y == 27:
                bl[y, x] = ink
            else:
                bl[y, x] = skin_d
    out['blink'] = bl

    # 3. Talk 1: gentle half-open conversational mouth (brows 100% locked!)
    t1 = base_rgba.copy()
    t1[41, 19:26] = ink
    t1[42, 20:25] = tongue
    t1[42, 19] = lip_d
    t1[42, 25] = lip_d
    t1[43, 20:25] = skin_d
    out['talk1'] = t1

    # 4. Talk 2: open speaking mouth with hint of ivory upper teeth (brows 100% locked!)
    t2 = base_rgba.copy()
    t2[41, 19:26] = teeth
    t2[41, 18] = ink
    t2[41, 26] = ink
    t2[42, 19:26] = ink
    t2[43, 20:25] = tongue
    t2[43, 19] = ink
    t2[43, 25] = ink
    t2[44, 20:25] = lip_d
    out['talk2'] = t2

    return out


def _downsample_sharp_native(hd_rgba, tw=20, th=26):
    """
    Create crisp native-resolution 20x26 head from the exact 40x52 refface.png head
    with clean white sclera glint pixels & crisp curled mustache silhouette!
    """
    im = Image.fromarray(hd_rgba, mode='RGBA')
    small = np.array(im.resize((tw, th), Image.Resampling.LANCZOS))
    # Crisp binary alpha threshold so outline stays razor-sharp (zero fuzzy edge halo!)
    small[..., 3] = np.where(small[..., 3] > 110, 255, 0).astype(np.uint8)
    return small


def build_refface_heads():
    """
    Returns dict:
      'hd': { 'idle', 'smile', 'blink', 'talk1', 'talk2' } -> 40x52 RGBA PixelCanvas
      'native': { 'idle', 'smile', 'blink', 'talk1', 'talk2' } -> 20x26 RGBA PixelCanvas (crisp room scale!)
    """
    base = _extract_clean_40x52()
    hd_dict = _make_hd_expressions(base)

    hd_canvases = {}
    native_canvases = {}
    for k, arr in hd_dict.items():
        hc = PixelCanvas(arr.shape[1], arr.shape[0])
        hc.buf = arr.copy()
        hd_canvases[k] = hc

        nat = _downsample_sharp_native(arr, tw=20, th=26)
        # Re-sharpen crisp signature 1px white sclera glints & dark irises on native scale!
        if k != 'blink':
            nat[13, 8] = (248, 246, 240, 255)   # left eye sclera glint
            nat[13, 7] = (38, 16, 10, 255)      # left iris
            nat[13, 15] = (248, 246, 240, 255)  # right eye sclera glint
            nat[13, 14] = (38, 16, 10, 255)     # right iris
        else:
            nat[13, 7:10] = (46, 18, 10, 255)
            nat[13, 13:16] = (46, 18, 10, 255)
        # Crisp curled mustache tip pixels
        if k == 'talk1':
            nat[20, 10:13] = (44, 14, 10, 255)
            nat[21, 10:13] = (176, 72, 64, 255)
        elif k == 'talk2':
            nat[20, 10:13] = (240, 234, 222, 255)
            nat[21, 10:13] = (176, 72, 64, 255)

        nc = PixelCanvas(nat.shape[1], nat.shape[0])
        nc.buf = nat
        native_canvases[k] = nc

    return {'hd': hd_canvases, 'native': native_canvases}
