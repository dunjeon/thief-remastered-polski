"""Subtitle translation workflow for Thief Remastered Polish.

  python3 -I tools/subs_tool.py export <loc_english.txt> <speakers.json> <workdir>
      Writes <workdir>/todo/<group>.tsv  (KEY<TAB>English, one row per unique English text per group)
      and <workdir>/todo/_captions.tsv (unique "(...)" sound captions, shared by all groups).
  python3 -I tools/subs_tool.py merge <loc_english.txt> <speakers.json> <workdir> <out_overrides.txt>
      Reads <workdir>/done/*.tsv (KEY<TAB>Polish, loc-escaped) and expands each translation to every
      subtitle key in the same group with the same English text. Captions expand globally.

Groups = speaker .SUB file (gender/voice), with prefix fallback for keys the .SUB files do not list.
"""
import json, os, re, sys
from collections import defaultdict, OrderedDict

def load_subs(loc):
    sec, rows = None, OrderedDict()
    for line in open(loc, encoding='utf-8'):
        if line.startswith('['):
            sec = line.strip().strip('[]'); continue
        m = re.match(r'\$(\S+)\s*=\s*"(.*)"\s*$', line.rstrip('\n'))
        if m and sec == 'subtitles':
            rows[m.group(1)] = m.group(2)
    return rows

def prefix(k):
    m = re.match(r'[A-Za-z]+\d?', k)
    return (m.group(0) if m else k[:3]).upper()

def groups(rows, spk):
    by_prefix = defaultdict(lambda: defaultdict(int))
    for k in rows:
        if k in spk:
            by_prefix[prefix(k)][spk[k][1]] += 1
            by_prefix[prefix(k)[:2]][spk[k][1]] += 1
    g = {}
    for k in rows:
        if k in spk:
            g[k] = spk[k][1]
        else:
            for p in (prefix(k), prefix(k)[:2]):
                if p in by_prefix:
                    g[k] = max(by_prefix[p].items(), key=lambda x: x[1])[0]; break
            else:
                g[k] = 'UNKNOWN_' + prefix(k)
        g[k] = re.sub(r'\.SUB$', '', g[k], flags=re.I)
    return g

is_caption = lambda t: re.fullmatch(r'\s*\([^()]*\)\s*', t) is not None

def export(loc, spkf, work):
    rows, spk = load_subs(loc), json.load(open(spkf))
    g = groups(rows, spk)
    os.makedirs(os.path.join(work, 'todo'), exist_ok=True)
    seen, out, caps = set(), defaultdict(list), OrderedDict()
    for k, t in rows.items():
        if is_caption(t):
            caps.setdefault(t.strip(), k); continue
        if (g[k], t) in seen:
            continue
        seen.add((g[k], t)); out[g[k]].append((k, t))
    for grp, lst in out.items():
        with open(os.path.join(work, 'todo', grp + '.tsv'), 'w', encoding='utf-8') as f:
            for k, t in lst:
                f.write(f'{k}\t{t}\n')
    with open(os.path.join(work, 'todo', '_captions.tsv'), 'w', encoding='utf-8') as f:
        for t, k in caps.items():
            f.write(f'{k}\t{t}\n')
    for grp, lst in sorted(out.items(), key=lambda x: -len(x[1])):
        print(f'{grp:24} {len(lst):5} lines {sum(len(t.split()) for _, t in lst):6} words')
    print(f'{"_captions":24} {len(caps):5}')

def merge(loc, spkf, work, outp):
    rows, spk = load_subs(loc), json.load(open(spkf))
    g = groups(rows, spk)
    tr = {}
    done = os.path.join(work, 'done')
    for f in sorted(os.listdir(done)) if os.path.isdir(done) else []:
        if not f.endswith('.tsv'):
            continue
        for n, line in enumerate(open(os.path.join(done, f), encoding='utf-8'), 1):
            line = line.rstrip('\n')
            if not line.strip() or line.startswith('#'):
                continue
            if '\t' not in line:
                sys.exit(f'{f}:{n}: missing TAB')
            k, pl = line.split('\t', 1)
            if k not in rows:
                sys.exit(f'{f}:{n}: unknown key {k}')
            if re.search(r'[\u0400-\u04FF\u0370-\u03FF]', pl):
                sys.exit(f'{f}:{n}: Cyrillic/Greek character in {k}: {pl!r}')
            if re.search(r'(?<!\\)"', pl):
                sys.exit(f'{f}:{n}: unescaped quote in {k}')
            tr[k] = pl
    by_text = {}
    cap = {}
    for k, pl in tr.items():
        t = rows[k]
        if is_caption(t):
            cap[t.strip()] = pl
        by_text[(g[k], t)] = pl
    out, missing = [], defaultdict(int)
    for k, t in rows.items():
        pl = tr.get(k) or (cap.get(t.strip()) if is_caption(t) else None) or by_text.get((g[k], t))
        if pl is None:
            missing[g[k]] += 1; continue
        out.append(f'[subtitles] ${k} = "{pl}"')
    open(outp, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(f'translated {len(out)} of {len(rows)} subtitle entries')
    for grp, n in sorted(missing.items(), key=lambda x: -x[1]):
        print(f'  still English: {grp:24} {n}')

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'export':
        export(*sys.argv[2:5])
    elif cmd == 'merge':
        merge(*sys.argv[2:6])
