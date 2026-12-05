#!/usr/bin/env python3
"""Make Polish versions of the game's two English book fonts.

The English books use j.d.ttf (handwriting: notes, letters) and Delphin-Two.otf
(calligraphy: books, scrolls). Neither has Polish letters, so other languages fall back
to other fonts. This script adds the 18 Polish letters to copies of both fonts, built
only from marks the fonts already contain, so the new letters use the same pen:

  acute (ć ń ś ź, Ć Ń Ś Ź)  the accent of ó / Ó
  dot (ż Ż)                  the dot of i
  ogonek (ą ę Ą Ę)           Delphin: the cedilla of ç, turned 180°; j.d: its comma, mirrored
  stroke (ł Ł)               the font's hyphen, shortened and tilted

The fonts are read from the player's own game (base.kpf) at build time, so this repository
contains no font files.

    python3 tools/font_tool.py <base.kpf> <outdir>
writes <outdir>/jd-polski.ttf and <outdir>/Delphin-Two-polski.otf
"""
import io
import math
import os
import sys
import zipfile

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, replayRecording
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

POLISH = 'ąćęłńśźżĄĆĘŁŃŚŹŻ'   # ó Ó already exist in both fonts

FONTS = {
    # file in base.kpf -> (output name, settings)
    'fonts/j.d.ttf': ('jd-polski.ttf', dict(
        ogonek_from='comma', ogonek_turn='mirror', ogonek_scale=0.62, ogonek_at=0.55, ogonek_dy=40,
        stroke_len=0.55, stroke_upper=1.5, stroke_thick=0.70, stroke_angle=22, stroke_y_lower=0.46, stroke_y_upper=0.42,
        dot_scale=0.85, family='j.d. Polski')),
    'fonts/Delphin-Two.otf': ('Delphin-Two-polski.otf', dict(
        ogonek_from='cedilla', ogonek_turn='rot180', ogonek_scale=0.95, ogonek_at=0.6, ogonek_dy=30,
        stroke_len=0.62, stroke_upper=1.6, stroke_thick=1.25, stroke_angle=24, stroke_y_lower=0.50, stroke_y_upper=0.42,
        dot_scale=0.80, family='Delphin Two Polski')),
}


# ---------- outline helpers ----------
def contours(gs, name):
    pen = DecomposingRecordingPen(gs)
    gs[name].draw(pen)
    out, cur = [], []
    for op, args in pen.value:
        cur.append((op, args))
        if op in ('closePath', 'endPath'):
            out.append(cur)
            cur = []
    return out


def bounds(gs, recs):
    b = BoundsPen(gs)
    for r in recs:
        replayRecording(r, b)
    return b.bounds


def transform(recs, m):
    """Apply an affine matrix (a, b, c, d, e, f) to recorded contours."""
    out = []
    for r in recs:
        rp = DecomposingRecordingPen({})
        replayRecording(r, TransformPen(rp, m))
        out.append(rp.value)
    return out


def flip_contour(rec):
    """Reverse a recorded contour (needed after mirroring, to keep the winding direction)."""
    from fontTools.pens.reverseContourPen import ReverseContourPen
    rp = DecomposingRecordingPen({})
    replayRecording(rec, ReverseContourPen(rp))
    return rp.value


def area(gs, rec):
    from fontTools.pens.areaPen import AreaPen
    p = AreaPen(gs)
    replayRecording(rec, p)
    return p.value


def same_winding(gs, rec, base):
    outer = max(base, key=lambda c: abs(area(gs, c)))
    return (area(gs, rec) > 0) == (area(gs, outer) > 0)


def translate(recs, dx, dy):
    return transform(recs, (1, 0, 0, 1, dx, dy))


def ink_runs(gs, recs, y, xmin, xmax):
    """All ink runs of the outline along a horizontal line at height y, left to right."""
    from fontTools.pens.pointInsidePen import PointInsidePen
    runs, start = [], None
    step = max(2, int((xmax - xmin) / 400))
    for x in range(int(xmin) - 2, int(xmax) + 3 + step, step):
        p = PointInsidePen(gs, (x, y))
        for r in recs:
            replayRecording(r, p)
        inside = p.getResult()
        if inside and start is None:
            start = x
        if not inside and start is not None:
            runs.append((start, x))
            start = None
    return runs


def ink_span(gs, recs, y, xmin, xmax):
    """Leftmost ink run of the outline along a horizontal line at height y (for stems)."""
    from fontTools.pens.pointInsidePen import PointInsidePen
    run, start = None, None
    step = max(2, int((xmax - xmin) / 400))
    for x in range(int(xmin) - 2, int(xmax) + 3, step):
        p = PointInsidePen(gs, (x, y))
        for r in recs:
            replayRecording(r, p)
        inside = p.getResult()
        if inside and start is None:
            start = x
        if not inside and start is not None:
            run = (start, x)
            break
    return run


# ---------- marks taken from the font ----------
def extract_marks(f, gs, cm, s):
    def g(ch):
        return cm[ord(ch)]

    def extra(accented, base, above=True):
        bc = contours(gs, g(base))
        top = bounds(gs, bc)[3]
        bottom = bounds(gs, bc)[1]
        ex = [c for c in contours(gs, g(accented))
              if (bounds(gs, [c])[1] > top - 5 if above else bounds(gs, [c])[3] < bottom + 5)]
        if not ex:
            raise SystemExit(f'no mark found in {accented}')
        return ex

    m = {}
    o_b = bounds(gs, contours(gs, g('o')))
    m['acute'] = extra('ó', 'o')
    m['acute_ref'] = o_b
    O_b = bounds(gs, contours(gs, g('O')))
    m['Acute'] = extra('Ó', 'O')
    m['Acute_ref'] = O_b
    # dot of i: the contour above the stem
    ic = contours(gs, g('i'))
    m['dot'] = [max(ic, key=lambda c: bounds(gs, [c])[1])]
    # ogonek
    if s['ogonek_from'] == 'cedilla':
        cc = contours(gs, g('ç'))
        og = [c for c in cc if bounds(gs, [c])[3] < 0]
    else:
        og = contours(gs, g(','))
    sc = s['ogonek_scale']
    # turn the mark into an ogonek shape (it must start at the top, curve down to the left and
    # end with a foot to the right), then put its top tip at (0, 0): that tip joins the letter
    if s['ogonek_turn'] == 'mirror':
        og = [flip_contour(c) for c in transform(og, (-sc, 0, 0, sc, 0, 0))]
    else:   # rot180 keeps the winding
        og = transform(og, (-sc, 0, 0, -sc, 0, 0))
    pts = [pt for r in og for _, args in r for pt in args]
    tip = max(pts, key=lambda pt: (pt[1], pt[0]))
    m['ogonek'] = translate(og, -tip[0], -tip[1])
    # stroke: the hyphen, tilted
    hy = contours(gs, g('-'))
    hb = bounds(gs, hy)
    hcx, hcy = (hb[0] + hb[2]) / 2, (hb[1] + hb[3]) / 2
    hy = translate(hy, -hcx, -hcy)
    m['stroke'] = hy
    m['stroke_w'] = hb[2] - hb[0]
    m['stroke_h'] = hb[3] - hb[1]
    m['xheight'] = bounds(gs, contours(gs, g('x')))[3]
    return m


# ---------- building the Polish letters ----------
def build_letter(ch, gs, cm, m, s):
    import unicodedata
    base_ch = unicodedata.normalize('NFD', ch)[0] if ch not in 'łŁ' else ('l' if ch == 'ł' else 'L')
    upper = ch.isupper()
    bname = cm[ord(base_ch)]
    base = contours(gs, bname)
    adv = gs[bname].width
    bb = bounds(gs, base)
    bcx = (bb[0] + bb[2]) / 2
    parts = list(base)

    if ch in 'ćńśźĆŃŚŹ':
        mark, ref = (m['Acute'], m['Acute_ref']) if upper else (m['acute'], m['acute_ref'])
        # same horizontal offset from the letter's centre and same gap above it as on ó / Ó
        dx = bcx - (ref[0] + ref[2]) / 2
        dy = bb[3] - ref[3]
        parts += translate(mark, dx, dy)
    elif ch in 'żŻ':
        dot = m['dot']
        db = bounds(gs, dot)
        sc = s['dot_scale'] * (1.1 if upper else 1.0)
        dw = (db[2] - db[0]) * sc
        ref = m['Acute_ref'] if upper else m['acute_ref']
        acute = m['Acute'] if upper else m['acute']
        gap = bounds(gs, acute)[1] - ref[3]          # the gap the font leaves under an acute
        x0 = bcx - dw / 2
        y0 = bb[3] + max(gap, 25)
        parts += transform(dot, (sc, 0, 0, sc, x0 - db[0] * sc, y0 - db[1] * sc))
    elif ch in 'ąęĄĘ':
        og = m['ogonek']
        ob = bounds(gs, og)
        ow = ob[2] - ob[0]
        # the tip joins the letter's rightmost foot, a little inside it so the two connect
        yfoot = max(bb[1], 0) + m['xheight'] * 0.06
        runs = ink_runs(gs, base, yfoot, bb[0], bb[2])
        foot = runs[-1] if runs else (bb[2] - ow, bb[2])
        x0 = foot[0] + (foot[1] - foot[0]) * s['ogonek_at']
        y0 = max(bb[1], 0) + s['ogonek_dy']
        parts += translate(og, x0, y0)
    elif ch in 'łŁ':
        L = (m['xheight'] * s['stroke_len'] * (s['stroke_upper'] if upper else 1)) / m['stroke_w']
        T = s['stroke_thick'] * L
        a = math.radians(s['stroke_angle'])
        # scale (L along the bar, T across), then rotate
        mtx = (L * math.cos(a), L * math.sin(a), -T * math.sin(a), T * math.cos(a), 0, 0)
        bar = transform(m['stroke'], mtx)
        y = m['xheight'] * (s['stroke_y_upper'] if upper else s['stroke_y_lower'])
        if upper:
            span = ink_span(gs, base, y, bb[0], bb[2]) or (bb[0], bb[0] + (bb[2] - bb[0]) * 0.3)
            x = (span[0] + span[1]) / 2
        else:
            span = ink_span(gs, base, y, bb[0], bb[2]) or (bb[0], bb[2])
            x = (span[0] + span[1]) / 2
        parts += translate(bar, x, y)

    # marks must wind the same way as the letter, or overlapping parts cancel out
    parts = list(base) + [c if same_winding(gs, c, base) else flip_contour(c) for c in parts[len(base):]]
    nb = bounds(gs, parts)
    # keep the new glyph inside its advance width so it does not run into the next letter
    lsb_shift = max(0, bb[0] - nb[0]) if nb[0] < min(bb[0], 0) else 0
    if lsb_shift:
        parts = translate(parts, lsb_shift, 0)
        adv += lsb_shift
    nb = bounds(gs, parts)
    if nb[2] > adv + 10 and nb[2] > bb[2]:
        adv += int(nb[2] - max(adv, bb[2]))
    return parts, int(round(adv))


def glyph_name(ch):
    import unicodedata
    n = unicodedata.name(ch)       # e.g. LATIN SMALL LETTER A WITH OGONEK
    letter = n.split('LETTER ')[1].split(' WITH ')[0]
    mark = n.split(' WITH ')[1].lower().replace(' above', '').replace('dot', 'dotaccent').replace('stroke', 'slash')
    letter = letter.lower() if 'SMALL' in n else letter
    return letter + mark


def add_glyphs(font, new):
    """new: {char: (contours, advance)}"""
    from fontTools.pens.recordingPen import replayRecording
    order = list(font.getGlyphOrder())
    names = {}
    for ch in new:
        name = glyph_name(ch)
        while name in order or name in names.values():
            name += '.pl'
        names[ch] = name
    if 'glyf' in font:
        from fontTools.pens.ttGlyphPen import TTGlyphPen
        for ch, (recs, adv) in new.items():
            pen = TTGlyphPen(None)
            for r in recs:
                replayRecording(r, pen)
            g = pen.glyph()
            font['glyf'][names[ch]] = g
            g.recalcBounds(font['glyf'])
            font['hmtx'][names[ch]] = (adv, g.xMin if g.numberOfContours else 0)
        font.setGlyphOrder(order + [names[c] for c in new])
    else:
        from fontTools.pens.t2CharStringPen import T2CharStringPen
        cff = font['CFF '].cff
        td = cff.topDictIndex[0]
        cs = td.CharStrings
        priv = td.Private
        for ch, (recs, adv) in new.items():
            pen = T2CharStringPen(adv, None)
            for r in recs:
                replayRecording(r, pen)
            c = pen.getCharString(private=priv, globalSubrs=cff.GlobalSubrs)
            name = names[ch]
            cs.charStringsIndex.append(c)
            cs.charStrings[name] = len(cs.charStringsIndex) - 1
            td.charset.append(name)
            font['hmtx'][name] = (adv, 0)
        font.setGlyphOrder(order + [names[c] for c in new])
        # left side bearings from the outlines
        gs = font.getGlyphSet()
        for ch in new:
            bp = BoundsPen(gs)
            gs[names[ch]].draw(bp)
            font['hmtx'][names[ch]] = (new[ch][1], int(bp.bounds[0]) if bp.bounds else 0)
    for t in font['cmap'].tables:
        if t.isUnicode():
            for ch in new:
                t.cmap[ord(ch)] = names[ch]
    return names


def copy_kerning(font, names, base_of):
    """Give each new letter the same GPOS kerning classes as its base letter."""
    if 'GPOS' not in font:
        return
    for lk in font['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            ltype = getattr(st, 'ExtensionLookupType', lk.LookupType)   # unwrap Extension (type 9)
            st = getattr(st, 'ExtSubTable', st)
            if ltype == 2 and getattr(st, 'Format', None) == 2:        # pair kerning by class
                cov = st.Coverage.glyphs
                for ch, n in names.items():
                    b = base_of[ch]
                    if b in cov and n not in cov:
                        cov.append(n)
                    if b in st.ClassDef1.classDefs:
                        st.ClassDef1.classDefs[n] = st.ClassDef1.classDefs[b]
                    if b in st.ClassDef2.classDefs:
                        st.ClassDef2.classDefs[n] = st.ClassDef2.classDefs[b]
                order = {g: i for i, g in enumerate(font.getGlyphOrder())}
                st.Coverage.glyphs = sorted(set(cov), key=order.get)


def rename(font, family):
    for rec in font['name'].names:
        if rec.nameID in (1, 3, 4, 16, 21):
            rec.string = family
        elif rec.nameID == 6:
            rec.string = family.replace(' ', '-')
    if 'CFF ' in font:
        cff = font['CFF '].cff
        cff.fontNames = [family.replace(' ', '-')]
        td = cff.topDictIndex[0]
        td.FullName = family
        td.FamilyName = family


def make(data, settings):
    import unicodedata
    f = TTFont(io.BytesIO(data), recalcTimestamp=False)   # same input -> same bytes
    cm = f.getBestCmap()
    missing = [c for c in POLISH if ord(c) not in cm]
    gs = f.getGlyphSet()
    m = extract_marks(f, gs, cm, settings)
    new = {c: build_letter(c, gs, cm, m, settings) for c in missing}
    names = add_glyphs(f, new)
    base_of = {}
    for c in names:
        b = 'l' if c == 'ł' else 'L' if c == 'Ł' else unicodedata.normalize('NFD', c)[0]
        base_of[c] = f.getBestCmap()[ord(b)]
    copy_kerning(f, names, base_of)
    rename(f, settings['family'])
    # tables of per-size device widths are made for the old glyph count: drop them
    # (they are optional; renderers then use the outlines and hmtx)
    for tag in ('hdmx', 'LTSH', 'VDMX'):
        if tag in f:
            del f[tag]
    os2 = f['OS/2']                         # tell font pickers the new letters are there
    os2.recalcUnicodeRanges(f)
    codes = [c for c in f.getBestCmap() if c < 0x10000]
    os2.usFirstCharIndex, os2.usLastCharIndex = min(codes), max(codes)
    out = io.BytesIO()
    f.save(out)
    return out.getvalue(), sorted(new)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    kpf, outdir = sys.argv[1:]
    os.makedirs(outdir, exist_ok=True)
    with zipfile.ZipFile(kpf) as z:
        for src, (dst, s) in FONTS.items():
            data, added = make(z.read(src), s)
            with open(os.path.join(outdir, dst), 'wb') as fh:
                fh.write(data)
            check = TTFont(os.path.join(outdir, dst)).getBestCmap()
            miss = [c for c in POLISH + 'óÓ' if ord(c) not in check]
            if miss:
                sys.exit(f'{dst}: still missing {"".join(miss)}')
            print(f'{dst}: added {"".join(added)}')


if __name__ == '__main__':
    main()
