"""Cutscene subtitle (.srt) translation for the Polish (Portuguese-slot) mod.

  python3 -I tools/srt_tool.py export <movies_dir> <workdir>
      For every English cutscene .srt (or the French one when no English exists),
      writes <workdir>/todo/<name>.tsv:  N<TAB>text   (multi-line cues joined with ' | ')
      plus  frN<TAB>text  lines for on-screen text (briefing epigraphs): cues that exist
      only in the other languages' files. The English files leave them out because the
      English text is drawn into the video itself.
  python3 -I tools/srt_tool.py build <movies_dir> <workdir> <outdir>
      Reads <workdir>/done/<name>.tsv and writes <outdir>/<relpath>_pt.srt using the
      source file's cue timings with the Polish text (UTF-8 with BOM, CRLF). On-screen
      text cues (frN) use the French file's timings. A line keyed  @HH:MM:SS,mmm --> HH:MM:SS,mmm
      adds a cue of our own (text drawn into the video that no official subtitle covers).
      All cues are then sorted and renumbered.
"""
import os, re, sys

LANG = re.compile(r'_(de|es|fr|it|ja|pt|zh-Hans|zh-Hant)\.srt$')

def parse(path):
    t = open(path, encoding='utf-8-sig').read().replace('\r\n', '\n')
    cues = []
    for block in re.split(r'\n\s*\n', t.strip()):
        lines = block.split('\n')
        if len(lines) < 2 or '-->' not in lines[1]:
            continue
        cues.append((lines[0].strip(), lines[1].strip(), [l.strip() for l in lines[2:]]))
    return cues

def ms(tm):
    h, m, rest = tm.strip().split(':')
    sec, milli = rest.split(',')
    return ((int(h) * 60 + int(m)) * 60 + int(sec)) * 1000 + int(milli)

def onscreen(movies, rel):
    """Cues of the French file that do not overlap any English cue: text drawn into the video."""
    fr = os.path.join(movies, LANG.sub('', rel).removesuffix('.srt') + '_fr.srt')
    if LANG.search(rel) or not os.path.exists(fr):
        return []
    spans = [tuple(ms(x) for x in tm.split('-->')) for _, tm, _ in parse(os.path.join(movies, rel))]
    out = []
    for n, tm, txt in parse(fr):
        a, z = (ms(x) for x in tm.split('-->'))
        if max([min(z, ez) - max(a, ea) for ea, ez in spans] or [0]) <= 200:
            out.append(('fr' + n, tm, txt))
    return out

def sources(movies):
    out = {}
    for root, _, files in os.walk(movies):
        for f in files:
            if not f.endswith('.srt'):
                continue
            rel = os.path.relpath(os.path.join(root, f), movies)
            base = LANG.sub('', rel).removesuffix('.srt')
            if not LANG.search(f):
                out[base] = rel                      # English source
            elif f.endswith('_fr.srt'):
                out.setdefault(base, rel)            # French fallback (intro, success)
    return out

def export(movies, work):
    os.makedirs(os.path.join(work, 'todo'), exist_ok=True)
    for base, rel in sorted(sources(movies).items()):
        cues = parse(os.path.join(movies, rel))
        name = base.replace('/', '__')
        with open(os.path.join(work, 'todo', name + '.tsv'), 'w', encoding='utf-8') as f:
            f.write(f'# source: {rel}\n')
            for n, _, txt in cues + onscreen(movies, rel):
                f.write(f'{n}\t{" | ".join(txt)}\n')
        print(f'{base:20} {len(cues):3} cues  (from {rel})')

def build(movies, work, outdir):
    for base, rel in sorted(sources(movies).items()):
        name = base.replace('/', '__')
        done = os.path.join(work, 'done', name + '.tsv')
        if not os.path.exists(done):
            print(f'{base:20} NOT TRANSLATED'); continue
        tr = {}
        for line in open(done, encoding='utf-8'):
            line = line.rstrip('\n')
            if not line or line.startswith('#'):
                continue
            n, txt = line.split('\t', 1)
            tr[n] = txt
        cues = parse(os.path.join(movies, rel)) + onscreen(movies, rel)
        cues += [(n, n[1:].strip(), []) for n in tr if n.startswith('@')]   # extra cues, own timing
        cues.sort(key=lambda c: ms(c[1].split('-->')[0]))
        missing = [n for n, _, _ in cues if n not in tr]
        if missing:
            sys.exit(f'{base}: missing cues {missing}')
        dst = os.path.join(outdir, base + '_pt.srt')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, 'w', encoding='utf-8-sig', newline='\r\n') as f:
            for i, (n, tm, _) in enumerate(cues, 1):
                f.write(f'{i}\n{tm}\n' + '\n'.join(s.strip() for s in tr[n].split(' | ')) + '\n\n')
        print(f'{base:20} {len(cues):3} cues -> {dst}')

if __name__ == '__main__':
    {'export': lambda: export(*sys.argv[2:4]), 'build': lambda: build(*sys.argv[2:5])}[sys.argv[1]]()
