"""Polish photosensitivity warning screen (shown at game start, before the main menu).

The game picks gfx/warn_<language>_{720,2160}.dds from base.kpf; with the Polish text in the
Portuguese slot the game would show the Portuguese warning, so the patch replaces
gfx/warn_brazport_*.dds with a Polish one.

  python3 -I tools/warn_tool.py <base.kpf> <outdir>

Builds the Polish image from the user's own game files: the background is the per-pixel minimum
of all nine language versions (the text is bright and sits in different places in each, so the
minimum leaves only the painting), the text is set in MarcellusSC (shipped with the game, has
Polish letters) with a soft glow like the original, and it is saved as BC7 DDS with the same
size and mip chain as the original files. Writes <outdir>/gfx/warn_brazport_{720,2160}.dds and a
PNG preview.
"""
import io, os, sys, tempfile, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bc7

LANGS = ['english', 'french', 'italian', 'german', 'spanish', 'brazport', 'japanese', 'chinese_hans', 'chinese_hant']
FONT = 'fonts/MarcellusSC-Regular.ttf'

TITLE = 'OSTRZEŻENIE O NADWRAŻLIWOŚCI NA ŚWIATŁO'
PARAS = [
    'U niewielkiego odsetka osób mogą wystąpić napady padaczkowe pod wpływem niektórych '
    'migających świateł lub wzorów świetlnych.',
    'Kontakt z określonymi wzorami lub tłem na ekranie albo granie w gry wideo może wywołać '
    'u tych osób napad padaczkowy.',
    'Niektóre okoliczności mogą wywołać niewykryte wcześniej objawy padaczki nawet u osób, '
    'które nigdy nie miały napadów ani padaczki.',
    'Jeśli Ty lub ktoś z Twojej rodziny choruje na padaczkę, przed rozpoczęciem gry '
    'skonsultuj się z lekarzem.',
    'Jeśli podczas grania w grę wideo lub komputerową wystąpi u Ciebie którykolwiek z następujących '
    'objawów – zawroty głowy, zaburzenia widzenia, drganie oczu lub mięśni, utrata świadomości, '
    'dezorientacja, jakiekolwiek mimowolne ruchy lub drgawki – NATYCHMIAST przerwij grę '
    'i przed jej wznowieniem skonsultuj się z lekarzem.',
]

def wrap(draw, text, font, width):
    """Greedy wrap; a one-letter word (u, z, i, w, o, a) stays with the next word, as Polish
    typesetting requires."""
    words, glued = text.split(' '), []
    for w in words:
        if glued and len(glued[-1].split(' ')[-1]) == 1:
            glued[-1] += ' ' + w
        else:
            glued.append(w)
    lines, cur = [], ''
    for word in glued:
        t = (cur + ' ' + word).strip()
        if draw.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = word
    return lines + [cur]

def render(background, font_path):
    """Polish text over the background, laid out like the original at 3840x2160."""
    W, H = background.size
    s = W / 1280                                  # layout measured on the 1280x720 original
    text = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(text)
    title_font = ImageFont.truetype(font_path, round(40 * s))
    body_font = ImageFont.truetype(font_path, round(25 * s))
    tw = d.textlength(TITLE, font=title_font)
    d.text(((W - tw) / 2, 68 * s), TITLE, font=title_font, fill=255)
    y, line_h, gap = 150 * s, 27 * s, 25 * s
    for para in PARAS:
        for line in wrap(d, para, body_font, 1120 * s):
            lw = d.textlength(line, font=body_font)
            d.text(((W - lw) / 2, y), line, font=body_font, fill=255)
            y += line_h
        y += gap
    glow = text.filter(ImageFilter.GaussianBlur(6 * s)).point(lambda v: min(255, v * 2))
    out = background.convert('RGB')
    out = Image.composite(Image.new('RGB', out.size, (150, 160, 255)), out, glow.point(lambda v: v // 3))
    out = Image.composite(Image.new('RGB', out.size, (250, 248, 240)), out, text)
    return out.convert('RGBA'), y / s

def main(base_kpf, outdir):
    with zipfile.ZipFile(base_kpf) as z, tempfile.TemporaryDirectory() as tmp:
        font = os.path.join(tmp, 'font.ttf')
        open(font, 'wb').write(z.read(FONT))
        tmpl = {}
        for res in (2160, 720):
            p = os.path.join(tmp, f'brazport_{res}.dds')
            open(p, 'wb').write(z.read(f'gfx/warn_brazport_{res}.dds'))
            tmpl[res] = p
        layers = [np.asarray(Image.open(io.BytesIO(z.read(f'gfx/warn_{l}_2160.dds'))).convert('RGB'))
                  for l in LANGS]
        bg = Image.fromarray(np.min(np.stack(layers), axis=0))
        img, bottom = render(bg, font)
        if bottom > 690:
            sys.exit(f'text runs off the screen (bottom at {bottom:.0f}/720)')
        os.makedirs(os.path.join(outdir, 'gfx'), exist_ok=True)
        img.convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(outdir, 'warn_preview.png'))
        bc7.write_dds_like(tmpl[2160], img, os.path.join(outdir, 'gfx', 'warn_brazport_2160.dds'))
        bc7.write_dds_like(tmpl[720], img.resize((1280, 720), Image.LANCZOS),
                           os.path.join(outdir, 'gfx', 'warn_brazport_720.dds'))
    print(f'warning screen -> {outdir}/gfx/warn_brazport_{{720,2160}}.dds (preview: warn_preview.png)')

if __name__ == '__main__':
    main(*sys.argv[1:3])
