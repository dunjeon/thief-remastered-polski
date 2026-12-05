"""Minimal BC7 encoder (mode 6 only: one subset, RGBA 7.7.7.7 + p-bit endpoints, 4-bit indices).

Good enough for full-screen art and text; written so the Polish warning screen can be stored in
exactly the format the game ships (DXGI_FORMAT_BC7_UNORM DDS with a full mip chain).
Needs numpy and Pillow.
"""
import numpy as np
from PIL import Image

WEIGHTS = np.array([0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64], np.int32)

def _blocks(rgba):
    """HxWx4 uint8 (H, W multiples of 4) -> Nx16x4 int32, row-major blocks."""
    h, w, _ = rgba.shape
    b = rgba.reshape(h // 4, 4, w // 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4)
    return b.astype(np.int32)

def _quantize(ep):
    """ep: Nx4 float endpoint -> (c7 Nx4 int, p N int) with value = c7*2+p, best p per endpoint."""
    best_c, best_p, best_e = None, None, None
    for p in (0, 1):
        c = np.clip(np.rint((ep - p) / 2), 0, 127).astype(np.int32)
        err = ((c * 2 + p - ep) ** 2).sum(1)
        if best_e is None:
            best_c, best_p, best_e = c, np.full(len(ep), p, np.int32), err
        else:
            m = err < best_e
            best_c[m], best_p[m], best_e[m] = c[m], p, err[m]
    return best_c, best_p

def encode_blocks(px):
    """px: Nx16x4 int32 -> N x 16 bytes (uint8)."""
    n = len(px)
    f = px.astype(np.float64)
    mean = f.mean(1)
    d = f - mean[:, None, :]
    cov = np.einsum('nki,nkj->nij', d, d)
    axis = np.ones((n, 4)) / 2
    for _ in range(8):                                   # power iteration -> principal axis
        axis = np.einsum('nij,nj->ni', cov, axis)
        axis /= np.maximum(np.linalg.norm(axis, axis=1, keepdims=True), 1e-9)
    t = np.einsum('nki,ni->nk', d, axis)
    e0 = np.clip(mean + t.min(1)[:, None] * axis, 0, 255)
    e1 = np.clip(mean + t.max(1)[:, None] * axis, 0, 255)
    c0, p0 = _quantize(e0)
    c1, p1 = _quantize(e1)
    v0, v1 = c0 * 2 + p0[:, None], c1 * 2 + p1[:, None]
    pal = ((64 - WEIGHTS)[None, :, None] * v0[:, None, :] + WEIGHTS[None, :, None] * v1[:, None, :] + 32) >> 6
    dist = ((px[:, :, None, :] - pal[:, None, :, :]) ** 2).sum(-1)        # N x 16px x 16pal
    idx = dist.argmin(-1).astype(np.int64)
    swap = idx[:, 0] >= 8                                 # anchor index must fit in 3 bits
    c0[swap], c1[swap] = c1[swap].copy(), c0[swap].copy()
    p0[swap], p1[swap] = p1[swap].copy(), p0[swap].copy()
    idx[swap] = 15 - idx[swap]

    lo = np.full(n, 1 << 6, np.uint64)                    # mode 6
    pos = 7
    for ch in range(4):                                   # R0 R1 G0 G1 B0 B1 A0 A1
        for c in (c0, c1):
            lo |= c[:, ch].astype(np.uint64) << np.uint64(pos); pos += 7
    lo |= p0.astype(np.uint64) << np.uint64(63)
    hi = p1.astype(np.uint64)                             # bit 64
    hi |= idx[:, 0].astype(np.uint64) << np.uint64(1)     # anchor: 3 bits
    for i in range(1, 16):
        hi |= idx[:, i].astype(np.uint64) << np.uint64(4 + 4 * (i - 1))
    out = np.empty((n, 2), '<u8')
    out[:, 0], out[:, 1] = lo, hi
    return out.view(np.uint8).reshape(n, 16)

def encode_image(img):
    """PIL RGBA image -> BC7 bytes for one mip level (padded to whole blocks)."""
    w, h = img.size
    pw, ph = -(-w // 4) * 4, -(-h // 4) * 4
    a = np.zeros((ph, pw, 4), np.uint8)
    a[:h, :w] = np.asarray(img.convert('RGBA'))
    if pw > w: a[:, w:] = a[:, w - 1:w]
    if ph > h: a[h:, :] = a[h - 1:h, :]
    px = _blocks(a)
    out = [encode_blocks(px[i:i + 20000]) for i in range(0, len(px), 20000)]
    return np.concatenate(out).tobytes()

def write_dds_like(template_dds, img, out_path):
    """Write img as BC7 with the same header (size, mip count, format) as template_dds."""
    head = open(template_dds, 'rb').read(148)
    assert head[:4] == b'DDS ' and head[84:88] == b'DX10' and int.from_bytes(head[128:132], 'little') == 98
    h, w = int.from_bytes(head[12:16], 'little'), int.from_bytes(head[16:20], 'little')
    mips = max(1, int.from_bytes(head[28:32], 'little'))
    assert img.size == (w, h), (img.size, (w, h))
    data = []
    for level in range(mips):
        lw, lh = max(1, w >> level), max(1, h >> level)
        data.append(encode_image(img if level == 0 else img.resize((lw, lh), Image.LANCZOS)))
    with open(out_path, 'wb') as f:
        f.write(head)
        f.write(b''.join(data))
