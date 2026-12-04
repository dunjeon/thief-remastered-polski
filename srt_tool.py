"""Cutscene subtitle (.srt) translation for the Polish (Portuguese-slot) mod.

  python3 -I srt_tool.py export <movies_dir> <workdir>
      For every English cutscene .srt (or the French one when no English exists),
      writes <workdir>/todo/<name>.tsv:  N<TAB>text   (multi-line cues joined with ' | ')
  python3 -I srt_tool.py build <movies_dir> <workdir> <outdir>
      Reads <workdir>/done/<name>.tsv and writes <outdir>/<relpath>_pt.srt using the
      source file's cue numbers and timings with the Polish text (UTF-8 with BOM, CRLF).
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
            for n, _, txt in cues:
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
        cues = parse(os.path.join(movies, rel))
        missing = [n for n, _, _ in cues if n not in tr]
        if missing:
            sys.exit(f'{base}: missing cues {missing}')
        dst = os.path.join(outdir, base + '_pt.srt')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, 'w', encoding='utf-8-sig', newline='\r\n') as f:
            for n, tm, _ in cues:
                f.write(f'{n}\n{tm}\n' + '\n'.join(s.strip() for s in tr[n].split(' | ')) + '\n\n')
        print(f'{base:20} {len(cues):3} cues -> {dst}')

if __name__ == '__main__':
    {'export': lambda: export(*sys.argv[2:4]), 'build': lambda: build(*sys.argv[2:5])}[sys.argv[1]]()
