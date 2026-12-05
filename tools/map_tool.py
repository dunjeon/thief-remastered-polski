#!/usr/bin/env python3
"""Polish lettering for the Tarnished Mirror mission maps (missions 21-24).

The maps come from the game's HD map pack (mods/ttm_hd.kpf, intrface/missNN/english/*.dds,
2208x1440 DXT1). Each map page PAGE00N has region overlays P00NRxxx: full copies of the page
with one area highlighted. Every image of a page gets the same changes, listed in
translations/maps_pl.txt:

  erase   inside each box, dark (or red) ink is found, removed and filled in from the
          surrounding paper, keeping its texture; everything outside the boxes is untouched
  text    Polish lettering in one of three game fonts that match the original hands:
            marker  Caveat (bold, slanted)  - missions 21-22
            calli   Delphin-Two-polski      - mission 23
            hand    jd-polski               - mission 24
          (Caveat is read from the game's base.kpf; the other two are made by font_tool.py)

Nothing from the game is stored in the repository: the maps and fonts are read from the
player's game when building. The output keeps the original file names, sizes and mip
counts; the installers copy it to <game>/res, which the game reads before the map pack.

    python3 tools/map_tool.py build <game dir> <font_tool output dir> <maps_pl.txt> <outdir>
        -> <outdir>/intrface/missNN/english/*.dds (pages listed in maps_pl.txt + overlays)
    python3 tools/map_tool.py preview <game dir> <font_tool output dir> <maps_pl.txt> <page> <out.png>
        -> one page, before and after, for checking
    python3 tools/map_tool.py grid <game dir> <page> <x0> <y0> <x1> <y1> <out.png>
        -> a crop with a coordinate grid, for writing boxes in maps_pl.txt
"""
import io
import os
import re
import shlex
import struct
import sys
import zipfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

INK = {'black': (22, 19, 17), 'red': (128, 14, 18)}


# ---------- reading the spec ----------
def read_spec(path):
    """-> {page: [ops]}. page is 'miss22/page002' (lower case). Ops: ('erase', box, keeps) or ('text', dict)."""
    groups, cur = [], None
    for no, raw in enumerate(open(path, encoding='utf-8'), 1):
        if raw.lstrip().startswith('text'):     # the text may hold '#': a comment there is ' # ...'
            head, bar, txt = raw.rstrip('\n').partition('|')
            line = head.split('#', 1)[0] + bar + re.sub(r'\s+#(\s.*)?$', '', txt)
        else:
            line = raw.split('#', 1)[0].rstrip()
        if not line.strip():
            continue
        m = re.match(r'\s*\[(.+)\]\s*$', line)
        if m:       # [missNN/PAGEnnn ...]: several pages may share one list of changes;
            cur = []    # a page may appear in several sections, the changes add up
            groups.append(([n.lower() for n in m.group(1).split()], cur))   # file names vary in case
            continue
        if cur is None:
            sys.exit(f'{path}:{no}: entry before any [page]')
        word = line.split()[0]
        if word == 'erase':
            nums = [int(v) for v in line.split()[1:5]]
            keeps = [tuple(int(v) for v in k.split(',')) for k in re.findall(r'keep=(\S+)', line)]
            thr = re.search(r'thr=(\d+)', line)
            cur.append(('erase', tuple(nums), keeps, int(thr.group(1)) if thr else 30,
                        bool(re.search(r'\ball\b', line))))
        elif word == 'text':
            head, _, text = line.partition('|')
            text = text.strip().replace('\\n', '\n')
            parts = shlex.split(head)[1:]
            opts = {'font': parts[0], 'size': float(parts[1]), 'cx': float(parts[2]), 'cy': float(parts[3]),
                    'angle': 0.0, 'ink': 'black', 'align': 'center', 'spacing': 1.0, 'width': 1.0, 'text': text}
            for p in parts[4:]:
                k, v = p.split('=', 1)
                opts[k] = v if k in ('ink', 'align') else float(v)
            cur.append(('text', opts))
        else:
            sys.exit(f'{path}:{no}: unknown entry {word!r}')
    pages = {}
    for names, ops in groups:
        for name in names:
            pages.setdefault(name, []).extend(ops)
    return pages


# ---------- image helpers (numpy only) ----------
def box_blur(a, r):
    """Mean over a (2r+1)^2 window, edges handled by clamping. a: HxW or HxWxC float."""
    if r <= 0:
        return a
    pad = [(r + 1, r)] * 2 + [(0, 0)] * (a.ndim - 2)
    p = np.pad(a, pad, mode='edge')
    c = p.cumsum(0)
    c = c[2 * r + 1:] - c[:-2 * r - 1]
    c = c.cumsum(1)
    c = c[:, 2 * r + 1:] - c[:, :-2 * r - 1]
    return c / float((2 * r + 1) ** 2)


def dilate(mask, r):
    return box_blur(mask.astype(np.float32), r) > 1e-6


def fill_from_surroundings(img, mask, box):
    """Fill masked pixels of img (HxWx3 float) from the unmasked paper around them,
    then add paper texture taken from a nearby clean area."""
    x0, y0, x1, y1 = box
    m = 60
    X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(img.shape[1], x1 + m), min(img.shape[0], y1 + m)
    sub = img[Y0:Y1, X0:X1].copy()
    hole = mask[Y0:Y1, X0:X1]
    known = (~hole).astype(np.float32)
    # smooth fill: normalised blur, coarse to fine, so gradients and shadows carry over
    fill = None
    for r in (48, 24, 12, 6, 3):
        w = box_blur(known, r)
        est = box_blur(sub * known[..., None], r) / np.maximum(w[..., None], 1e-6)
        ok = w > 0.08
        fill = est if fill is None else np.where(ok[..., None], est, fill)
    # texture: paper grain from the cleanest small patch near the box (no lines, no ink),
    # mirrored and tiled over the area, so no map lines or letters are copied in
    detail = img - box_blur(img, 4)
    edges = np.abs(detail).max(-1) > 7
    P, R = 128, 400
    best = None
    for py in range(max(0, y0 - R), min(img.shape[0] - P, y1 + R), 32):
        for px in range(max(0, x0 - R), min(img.shape[1] - P, x1 + R), 32):
            if mask[py:py + P, px:px + P].any():
                continue
            score = edges[py:py + P, px:px + P].mean()
            if best is None or score < best[0]:
                best = (score, px, py)
    tex = np.zeros_like(sub)
    if best:
        patch = np.clip(detail[best[2]:best[2] + P, best[1]:best[1] + P], -8, 8)
        tile = np.concatenate([np.concatenate([patch, patch[:, ::-1]], 1),
                               np.concatenate([patch[::-1], patch[::-1, ::-1]], 1)], 0)
        reps = ((Y1 - Y0) // (2 * P) + 1, (X1 - X0) // (2 * P) + 1, 1)
        tex = np.tile(tile, reps)[:Y1 - Y0, :X1 - X0]
    out = np.where(hole[..., None], fill + tex, sub)
    img[Y0:Y1, X0:X1] = out


def ink_mask(img, box, keeps, thr, erase_all=False):
    """Dark or red ink inside box (minus keep boxes), relative to the local paper."""
    H, W = img.shape[:2]
    x0, y0, x1, y1 = box
    m = 40
    X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
    sub = img[Y0:Y1, X0:X1]
    L = sub @ np.array([0.299, 0.587, 0.114])
    red = sub[..., 0] - (sub[..., 1] + sub[..., 2]) / 2
    # paper level: blur that ignores the darkest pixels (two passes)
    bg = box_blur(L, 20)
    for _ in range(2):
        paper = (L > bg - thr).astype(np.float32)
        bg = box_blur(L * paper, 20) / np.maximum(box_blur(paper, 20), 1e-6)
    bred = box_blur(red, 20)
    ink = ((bg - L) > thr) | ((red - bred) > thr * 1.3)
    sel = np.zeros_like(ink)
    sel[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = True
    for k in keeps:
        sel[max(0, k[1] - Y0):k[3] - Y0, max(0, k[0] - X0):k[2] - X0] = False
    ink &= sel
    if not erase_all:
        # keep ink shapes that cross the box edge (walls, arrows): only letters lie fully inside
        im = Image.fromarray((ink * 255).astype(np.uint8)).copy()   # copy: floodfill needs its own buffer
        bx0, by0, bx1, by1 = x0 - X0, y0 - Y0, x1 - X0 - 1, y1 - Y0 - 1
        edge = [(x, by0) for x in range(bx0, bx1 + 1)] + [(x, by1) for x in range(bx0, bx1 + 1)] + \
               [(bx0, y) for y in range(by0, by1 + 1)] + [(bx1, y) for y in range(by0, by1 + 1)]
        for xy in edge:
            if im.getpixel(xy) == 255:
                ImageDraw.floodfill(im, xy, 128)
        ink = np.asarray(im) == 255
    full = np.zeros((H, W), bool)
    full[Y0:Y1, X0:X1] = ink
    return full


# ---------- lettering ----------
def game_fonts(game, fontdir):
    """{style: font file bytes}: Caveat from the game, the Polish book fonts from font_tool.py."""
    with zipfile.ZipFile(os.path.join(game, 'base.kpf')) as z:
        caveat = z.read('fonts/Caveat-VariableFont_wght.ttf')
    return {'marker': caveat,
            'calli': open(os.path.join(fontdir, 'Delphin-Two-polski.otf'), 'rb').read(),
            'hand': open(os.path.join(fontdir, 'jd-polski.ttf'), 'rb').read()}


# per style: slant (shear) and extra stroke weight (share of the font size)
STYLE = {'marker': (0.20, 0.010), 'calli': (0.0, 0.0), 'hand': (0.0, 0.008)}


def load_font(fonts, name, px):
    if name not in STYLE:
        sys.exit(f'unknown font {name!r}')
    f = ImageFont.truetype(io.BytesIO(fonts[name]), px)
    if name == 'marker':
        f.set_variation_by_axes([700])        # Caveat Bold, like a felt marker
    return (f,) + STYLE[name]


def draw_text(img, o, fonts):
    """Render the text as a coverage mask at 2x, slant/stretch/rotate it, put it at (cx, cy)."""
    S = 2
    lines = o['text'].split('\n')
    size = o['size']
    if 'fit' in o:      # shrink so the widest line is at most fit px wide (before slant/stretch)
        f0 = load_font(fonts, o['font'], int(size * S))[0]
        widest = max(f0.getlength(t) for t in lines) * o['width'] / S
        size = min(size, size * o['fit'] / widest)
    font, slant, bold = load_font(fonts, o['font'], int(size * S))
    slant = o.get('slant', slant)
    bold = o.get('bold', bold) * size * S
    asc, desc = font.getmetrics()
    lh = int((asc + desc) * 0.82 * o['spacing'])
    widths = [font.getlength(t) for t in lines]
    Wt = int(max(widths) + asc)
    Ht = int(lh * (len(lines) - 1) + asc + desc + asc * 0.5)
    canvas = Image.new('L', (Wt + 2 * Ht, Ht * 2), 0)
    d = ImageDraw.Draw(canvas)
    for i, (t, w) in enumerate(zip(lines, widths)):
        x = Ht + (Wt - w) / 2 if o['align'] == 'center' else Ht + (0 if o['align'] == 'left' else Wt - w)
        d.text((x, Ht / 2 + i * lh), t, font=font, fill=255)
    if bold > 0:      # thicker strokes, like a felt marker
        a = np.asarray(canvas.filter(ImageFilter.GaussianBlur(bold)), np.float32) / 255
        canvas = Image.fromarray((np.clip((a - 0.12) / 0.3, 0, 1) * 255).astype(np.uint8))
    # slant (shear around the middle) and horizontal stretch
    cw, ch = canvas.size
    sx = o['width']
    canvas = canvas.transform((int(cw * sx) + 1, ch), Image.AFFINE,
                              (1 / sx, slant, -slant * ch / 2, 0, 1, 0), Image.BICUBIC)
    canvas = canvas.rotate(o['angle'], resample=Image.BICUBIC, expand=True)
    bb = canvas.getbbox()
    if not bb:
        return
    canvas = canvas.crop(bb)
    canvas = canvas.resize((max(1, canvas.width // S), max(1, canvas.height // S)), Image.LANCZOS)
    a = np.asarray(canvas, np.float32) / 255 * 0.96
    x0 = int(round(o['cx'] - a.shape[1] / 2))
    y0 = int(round(o['cy'] - a.shape[0] / 2))
    H, W = img.shape[:2]
    ax0, ay0 = max(0, -x0), max(0, -y0)
    x0c, y0c = max(0, x0), max(0, y0)
    x1c, y1c = min(W, x0 + a.shape[1]), min(H, y0 + a.shape[0])
    a = a[ay0:ay0 + (y1c - y0c), ax0:ax0 + (x1c - x0c)][..., None]
    ink = np.array(INK[o['ink']], np.float32)
    region = img[y0c:y1c, x0c:x1c]
    # ink takes on a little of the paper's texture, like the original lettering
    texture = (region - box_blur(region, 3)) * 0.35
    img[y0c:y1c, x0c:x1c] = region * (1 - a) + (ink + texture) * a


def apply_page(rgb, ops, fonts):
    img = rgb.astype(np.float32)
    for op in ops:
        if op[0] == 'erase':
            _, box, keeps, thr, erase_all = op
            H, W = img.shape[:2]                   # boxes may reach past the edge of the map
            box = (max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3]))
            if box[0] >= box[2] or box[1] >= box[3]:
                continue
            mask = dilate(ink_mask(img, box, keeps, thr, erase_all), 3)
            if mask.any():
                fill_from_surroundings(img, mask, box)
    for op in ops:
        if op[0] == 'text':
            draw_text(img, op[1], fonts)
    return np.clip(img + 0.5, 0, 255).astype(np.uint8)


# ---------- DXT1 (BC1) writing ----------
def _to565(c):
    c = np.clip(np.rint(c), 0, 255).astype(np.int32)
    return ((c[..., 0] * 31 + 127) // 255 << 11) | ((c[..., 1] * 63 + 127) // 255 << 5) | ((c[..., 2] * 31 + 127) // 255)


def _from565(v):
    r = (v >> 11) & 31
    g = (v >> 5) & 63
    b = v & 31
    return np.stack([(r * 255 + 15) // 31, (g * 255 + 31) // 63, (b * 255 + 15) // 31], -1).astype(np.float32)


def bc1_encode(rgb):
    """HxWx3 uint8 (H, W multiples of 4) -> DXT1 bytes. Endpoints: extremes along the colour's
    main axis (PCA) per block; 4-colour mode only (no transparency), like the original maps."""
    H, W = rgb.shape[:2]
    px = rgb.reshape(H // 4, 4, W // 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3).astype(np.float32)
    mean = px.mean(1, keepdims=True)
    cen = px - mean
    cov = np.einsum('nki,nkj->nij', cen, cen)
    v = np.ones((len(px), 3), np.float32)
    for _ in range(8):                       # power iteration for the main axis
        v = np.einsum('nij,nj->ni', cov, v)
        v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
    t = np.einsum('nki,ni->nk', cen, v)
    lo = mean[:, 0] + v * t.min(1, keepdims=True)
    hi = mean[:, 0] + v * t.max(1, keepdims=True)
    c0, c1 = _to565(hi), _to565(lo)
    swap = c0 < c1
    c0, c1 = np.where(swap, c1, c0), np.where(swap, c0, c1)
    p0, p1 = _from565(c0), _from565(c1)
    pal = np.stack([p0, p1, (2 * p0 + p1) / 3, (p0 + 2 * p1) / 3], 1)        # N x 4 x 3
    d = ((px[:, :, None, :] - pal[:, None, :, :]) ** 2).sum(-1)                # N x 16 x 4
    idx = d.argmin(-1).astype(np.uint32)
    same = c0 == c1                                                         # flat block
    idx[same] = 0
    bits = (idx << (2 * np.arange(16, dtype=np.uint32))).sum(1).astype(np.uint32)
    out = np.zeros((len(px), 8), np.uint8)
    out[:, 0:2] = np.frombuffer(c0.astype('<u2').tobytes(), np.uint8).reshape(-1, 2)
    out[:, 2:4] = np.frombuffer(c1.astype('<u2').tobytes(), np.uint8).reshape(-1, 2)
    out[:, 4:8] = np.frombuffer(bits.astype('<u4').tobytes(), np.uint8).reshape(-1, 4)
    return out.tobytes()


def write_dxt1_like(template, rgb, path):
    """Write rgb as DXT1 with the same 128-byte header (size, mip count) as the original file."""
    hdr = template[:128]
    if hdr[84:88] != b'DXT1':
        sys.exit(f'{path}: original is not DXT1')
    h, w = struct.unpack('<II', hdr[12:20])
    mips = max(1, struct.unpack('<I', hdr[28:32])[0])
    im = Image.fromarray(rgb)
    data = [hdr]
    for lvl in range(mips):
        mw, mh = max(1, w >> lvl), max(1, h >> lvl)
        m = im if lvl == 0 else im.resize((mw, mh), Image.BOX)
        a = np.asarray(m)
        pw, ph = (mw + 3) // 4 * 4, (mh + 3) // 4 * 4
        if (pw, ph) != (mw, mh):
            a = np.pad(a, ((0, ph - mh), (0, pw - mw), (0, 0)), mode='edge')
        data.append(bc1_encode(a))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(b''.join(data))


# ---------- the map pack ----------
def page_images(z, page):
    """All files of a page: the page itself and its overlays. page = 'miss22/PAGE002'."""
    miss, name = page.split('/')
    k = int(re.match(r'page(\d+)$', name, re.I).group(1))
    out = []
    for n in z.namelist():
        m = re.match(rf'intrface/{miss}/english/(page{k:03d}|p{k:03d}r\d+)\.dds$', n, re.I)
        if m:
            out.append(n)
    return sorted(out)


def read_rgb(z, name):
    return np.asarray(Image.open(io.BytesIO(z.read(name))).convert('RGB'))


def map_pack(game):
    return os.path.join(game, 'mods', 'ttm_hd.kpf')


def build(game, fontdir, spec, outdir):
    pages = read_spec(spec)
    fonts = game_fonts(game, fontdir)
    kpf = map_pack(game)
    n = 0
    with zipfile.ZipFile(kpf) as z:
        for page, ops in pages.items():
            files = page_images(z, page)
            if not files:
                sys.exit(f'{page}: no such map page in {kpf}')
            for name in files:
                rgb = apply_page(read_rgb(z, name), ops, fonts)
                write_dxt1_like(z.read(name), rgb, os.path.join(outdir, name))
                n += 1
            print(f'{page}: {len(files)} images')
    print(f'maps: {n} images')


def preview(game, fontdir, spec, page, out):
    ops = read_spec(spec).get(page.lower(), [])
    fonts = game_fonts(game, fontdir)
    with zipfile.ZipFile(map_pack(game)) as z:
        name = [f for f in page_images(z, page) if re.search(r'/page\d+\.dds$', f, re.I)][0]
        before = read_rgb(z, name)
    after = apply_page(before, ops, fonts)
    a, b = Image.fromarray(before), Image.fromarray(after)
    w, h = a.width // 2, a.height // 2
    s = Image.new('RGB', (w, h * 2 + 10), (0, 0, 0))
    s.paste(a.resize((w, h), Image.LANCZOS), (0, 0))
    s.paste(b.resize((w, h), Image.LANCZOS), (0, h + 10))
    s.save(out)


def grid(game, page, x0, y0, x1, y1, out):
    with zipfile.ZipFile(map_pack(game)) as z:
        name = [f for f in page_images(z, page) if re.search(r'/page\d+\.dds$', f, re.I)][0]
        im = Image.fromarray(read_rgb(z, name)).crop((x0, y0, x1, y1))
    d = ImageDraw.Draw(im)
    step = 50
    for x in range((x0 // step + 1) * step, x1, step):
        d.line((x - x0, 0, x - x0, im.height), fill=(255, 0, 0) if x % 100 == 0 else (255, 160, 160), width=1)
        if x % 100 == 0:
            d.text((x - x0 + 2, 2), str(x), fill=(200, 0, 0))
    for y in range((y0 // step + 1) * step, y1, step):
        d.line((0, y - y0, im.width, y - y0), fill=(0, 0, 255) if y % 100 == 0 else (160, 160, 255), width=1)
        if y % 100 == 0:
            d.text((2, y - y0 + 2), str(y), fill=(0, 0, 200))
    im.save(out)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['build'] and len(a) == 5:
        build(*a[1:])
    elif a[:1] == ['preview'] and len(a) == 6:
        preview(*a[1:])
    elif a[:1] == ['grid'] and len(a) == 8:
        grid(a[1], a[2], *map(int, a[3:7]), a[7])
    else:
        sys.exit(__doc__)
