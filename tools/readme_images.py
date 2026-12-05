"""Make the README pictures from the build output, so they always show the current mod.

Usage:
    python3 -I tools/readme_images.py <game dir> <outdir>

Needs a finished ./build.sh (reads patch/localization, patch/fonts, patch/res, patch/gfx).
Writes to <outdir> (normally docs/screenshots):
    ksiazka_list.jpg        a letter in the handwriting book font (jd-polski), on the game's HD parchment
    ksiazka_kaligrafia.jpg  a Hammerite text in the calligraphy book font (Delphin-Two-polski), on the HD prayer book
    mapa_ttm_przed_po.jpg   a Tarnished Mirror map detail, English original next to our Polish version
    mapa_ttm.jpg            a whole Tarnished Mirror map page in Polish
    ostrzezenie.jpg         the Polish start-up warning screen

The books are drawn the way the game lays them out (font and size from the pt TEXTFONT.FON files, page
size 640x480 scaled 2x), but they are renders, not in-game screenshots.
"""
import io
import os
import re
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCALE = 2                       # the HD book art is 1280x960 for the game's 640x480 page


def loc_text(section, key):
    """One string from the built Polish language file, with \\n and \\" unescaped."""
    t = open(os.path.join(ROOT, 'patch', 'localization', 'loc_portuguese.txt'), encoding='utf-8').read()
    sec = t.split('[' + section + ']', 1)[1].split('\n[', 1)[0]
    m = re.search(r'^\$' + key + r' = "((?:[^"\\]|\\.)*)"', sec, re.M | re.I)
    return m.group(1).replace('\\n', '\n').replace('\\"', '"')


def font_size(style):
    fon = open(os.path.join(ROOT, 'dist', 'Thief-Polski', 'dane', 'books', style, 'pt', 'TEXTFONT.FON')).read()
    face = re.search(r'typeface1=(.+)', fon).group(1).strip()
    return face, int(re.search(r'size=(\d+)', fon).group(1))


def wrap(draw, text, font, width):
    lines = []
    for para in text.split('\n'):
        line = ''
        for word in para.split(' '):
            trial = (line + ' ' + word) if line else word
            if draw.textlength(trial, font=font) <= width or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def book(game, style, pages, out, line_gap=1.25):
    """Text on the game's HD book art. pages = [(text, box)], box = text area in the game's 640x480 coordinates."""
    z = zipfile.ZipFile(os.path.join(game, 'mods', 'thiefee.kpf'))
    name = next(n for n in z.namelist() if n.lower() == f'books/{style.lower()}/book.dds')
    page = Image.open(io.BytesIO(z.read(name))).convert('RGBA')
    img = Image.new('RGB', page.size, (0, 0, 0))
    img.paste(page, (0, 0), page)
    face, size = font_size(style)
    font = ImageFont.truetype(os.path.join(ROOT, 'patch', 'fonts', face), size * SCALE)
    d = ImageDraw.Draw(img)
    step = round(size * SCALE * line_gap)
    for text, box in pages:
        x0, y0, x1, y1 = (v * SCALE for v in box)
        y = y0
        for line in wrap(d, text, font, x1 - x0):
            if y + step > y1:
                sys.exit(f'{style}: text does not fit its page')
            d.text((x0, y), line, font=font, fill=(0, 0, 0))
            y += step
    img.save(out, quality=92)


def dds(path_or_bytes):
    src = io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, bytes) else path_or_bytes
    return Image.open(src).convert('RGB')


def maps(game, page, crop, out_pair, out_full):
    z = zipfile.ZipFile(os.path.join(game, 'mods', 'ttm_hd.kpf'))
    en = dds(z.read(f'intrface/{page}.dds'))
    pl = dds(os.path.join(ROOT, 'patch', 'res', 'intrface', page + '.dds'))
    a, b = en.crop(crop), pl.crop(crop)
    gap, bar = 16, 64
    pair = Image.new('RGB', (a.width * 2 + gap, a.height + bar), (30, 27, 24))
    pair.paste(a, (0, bar))
    pair.paste(b, (a.width + gap, bar))
    d = ImageDraw.Draw(pair)
    label = ImageFont.truetype(os.path.join(ROOT, 'patch', 'fonts', 'Delphin-Two-polski.otf'), 40)
    d.text((12, 10), 'Oryginał / Original', font=label, fill=(225, 205, 160))
    d.text((a.width + gap + 12, 10), 'Spolszczenie / Polish', font=label, fill=(225, 205, 160))
    pair.save(out_pair, quality=90)
    pl.resize((pl.width * 2 // 3, pl.height * 2 // 3), Image.LANCZOS).save(out_full, quality=90)


def main():
    game, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    book(game, 'parch', [(loc_text('books/m2memo', 'page_0'), (100, 42, 555, 440))],
         os.path.join(outdir, 'ksiazka_list.jpg'))
    book(game, 'PBOOK', [(loc_text('books/m11obsrv', 'page_0'), (58, 45, 302, 440)),
                         (loc_text('books/m11obsrv', 'page_1'), (348, 45, 592, 440))],
         os.path.join(outdir, 'ksiazka_kaligrafia.jpg'), line_gap=1.08)
    maps(game, MAP_PAGE, MAP_CROP, os.path.join(outdir, 'mapa_ttm_przed_po.jpg'),
         os.path.join(outdir, 'mapa_ttm.jpg'))
    warn = dds(os.path.join(ROOT, 'patch', 'gfx', 'warn_brazport_2160.dds'))
    warn.resize((1920, 1080), Image.LANCZOS).save(os.path.join(outdir, 'ostrzezenie.jpg'), quality=90)
    print('README images ->', outdir)


MAP_PAGE = 'miss22/english/PAGE001'   # Dayport: our marker lettering
MAP_CROP = (330, 760, 1050, 1390)      # the Guildmaster's manor, the lift and the ocean, at full size

if __name__ == '__main__':
    main()
