"""Review sheet for the Polish translation (all areas) + applying reviewers' corrections.

  python3 -I review_sheet.py make
      -> review/arkusz_recenzji.csv : a sample of lines from every area (menus, base text, voice
         subtitles, new books/objectives, cutscenes) for reviewers to rate and correct.
  python3 -I review_sheet.py apply review/arkusz_recenzji.csv
      Reads the "Lepsza wersja / Better version" column and writes the corrections:
        - game text  -> translations/review_fixes_pl.txt (applied last by build.sh, so it wins;
                        a fix is applied to every key with the same English AND the same old Polish)
        - cutscenes  -> srt_work/done/<file>.tsv (the cue line is replaced)
      Then run ./build.sh.

CSV: ';' separated, UTF-8 with BOM (opens directly in Excel / LibreOffice).
"""
import csv, json, os, random, re, sys
from collections import defaultdict, OrderedDict

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from subs_tool import groups, is_caption

EN_LOC = os.path.join(D, 'subs_work', 'loc_english_ref.txt')
PL_LOC = os.path.join(D, 'patch', 'localization', 'loc_portuguese.txt')
SHEET = os.path.join(D, 'review', 'arkusz_recenzji.csv')
FIXES = os.path.join(D, 'translations', 'review_fixes_pl.txt')
SRT_TODO, SRT_DONE = os.path.join(D, 'srt_work', 'todo'), os.path.join(D, 'srt_work', 'done')
LINE = re.compile(r'^\[([^\]]+)\]\s+\$(\S+)(\s*<[^>]*>)?\s*=\s*"(.*)"\s*$')

HEADER = ['Nr', 'Obszar / Area', 'Postać / Speaker', 'Klucz / Key', 'Angielski / English',
          'Polski / Polish', 'Ocena 1-5 / Rating', 'Lepsza wersja / Better version', 'Uwagi / Notes']

LABEL = {
    'TG_GARRETT': 'Garrett', 'TTM_GARRETT': 'Garrett (TTM)', 'TG_KEEPER': 'Strażnik (Keeper)',
    'TG_GUARD1': 'Wartownik 1', 'TG_GUARD2': 'Wartownik 2', 'TG_GUARD3': 'Wartownik 3',
    'TG_HAMMER1': 'Młotodzierżca 1 (archaiczny)', 'TG_HAMMER2': 'Młotodzierżca 2 (archaiczny)',
    'TG_HAMMER3': 'Młotodzierżca 3 (archaiczny)', 'TG_THIEF1': 'Złodziej 1', 'TG_THIEF2': 'Złodziej 2',
    'TG_APE1': 'Małpolud 1 (łamana mowa)', 'TG_APE2': 'Małpolud 2 (łamana mowa)',
    'TG_MAGE1': 'Mag 1', 'TG_MAGE2': 'Mag 2', 'TG_SV1': 'Służący (M)', 'TG_SV2': 'Służąca (K)',
    'TG_OPERA1': 'Śpiewak (M)', 'TG_OPERA2': 'Christine, śpiewaczka (K)', 'TTM_DUCHESS': 'Księżna (K)',
    'TTM_FISHWOMAN': 'Rybia kobieta (K)', 'TTM_FISHMAN': 'Rybi człowiek (M)',
    'TG_CUTTY': 'Kusy', 'TG_EYE': 'Oko', 'TG_HAUNTS': 'Upiór', 'TG_KEEPER1': 'Strażnik (Keeper) 1',
    'TG_KEEPER2': 'Strażnik (Keeper) 2', 'TG_MISC_VOS': 'Różne głosy', 'TG_PRIS1': 'Więzień',
    'TG_RAMIREZ': 'Ramirez', 'TTM_GUARD1': 'Wartownik (TTM)', 'TTM_GUARD3': 'Wartownik 3 (TTM)',
    'TTM_SV1': 'Służący (TTM)', 'UNKNOWN_SS1': 'Wartownik z mieczem', 'TG_CONTRICK': 'Konstantyn / Szachraj',
    'TTM_CULTIST1': 'Kultysta 1', 'TTM_CULTIST2': 'Kultysta 2 (bez płci)',
    'TTM_GILBERT': 'Gilbert', 'TTM_GUILDMASTER': 'Mistrz Gildii', 'TTM_DOCKHAND1': 'Doker 1',
    'TTM_DOCKHAND2': 'Doker 2 (prostoduszny)', 'TTM_GUILDSMAN1': 'Członek gildii 1',
    'TTM_GUILDSMAN2': 'Członek gildii 2', 'TG_STORY': 'Narracja / Kusy / inne',
    'TG_MURUS': 'Murus', 'TG_HERMIT': 'Pustelnik', 'TG_RAMIREZ_PRIS': 'Ramirez / więźniowie',
}
AREA = {'menus': 'Menu i opcje / Menus', 'base': 'Książki, zadania, przedmioty / Books, goals, items',
        'subs': 'Napisy do dialogów / Voice subtitles', 'books': 'Misje 21-24 i inne książki / Missions 21-24, books',
        'fixes': 'Poprawki / Fixes', 'srt': 'Filmy i odprawy / Cutscenes, briefings'}

unesc = lambda s: s.replace('\\n', '\n').replace('\\"', '"')
esc = lambda s: s.replace('\r\n', '\n').replace('"', '\\"').replace('\n', '\\n')

def load_loc(path):
    sec, out = None, OrderedDict()
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('['):
            sec = line.strip('[]'); continue
        m = re.match(r'\$(\S+)(\s*<[^>]*>)?\s*=\s*"(.*)"\s*$', line)
        if m and sec:
            out[(sec, m.group(1) + (m.group(2) or '').strip())] = m.group(3)
    return out

def keys_of(path):
    ks = set()
    for line in open(path, encoding='utf-8'):
        m = LINE.match(line.rstrip('\n'))
        if m:
            ks.add((m.group(1).lower(), (m.group(2) + (m.group(3) or '').strip()).lower()))
    return ks

def make():
    en, pl = load_loc(EN_LOC), load_loc(PL_LOC)
    src = {}
    for area, f in (('menus', 'menus_pl.txt'), ('fixes', 'fixes_pl.txt'), ('subs', 'subs_pl.txt'), ('books', 'books_pl.txt')):
        for k in keys_of(os.path.join(D, 'translations', f)):
            src[k] = area
    rng = random.Random(7)
    rows = []

    def ok(k, minlen=12):
        e, p = en[k], pl.get(k)
        return p and p != e and len(e) >= minlen and not is_caption(e)

    def take(area, ks, n, label=lambda k: ''):
        seen, uniq = set(), []
        for k in sorted(ks):
            if en[k] not in seen:
                seen.add(en[k]); uniq.append(k)
        for k in rng.sample(uniq, min(n, len(uniq))):
            rows.append((AREA[area], label(k), f'[{k[0]}] ${k[1]}', unesc(en[k]), unesc(pl[k])))

    by_area = defaultdict(list)
    for k in en:
        if k[0] == 'subtitles':
            continue
        a = src.get((k[0].lower(), k[1].lower()), 'base')
        if ok(k, 4 if a == 'menus' else 12) and len(en[k]) < 900:
            by_area[a].append(k)
    take('menus', by_area['menus'], 25)
    by_top = defaultdict(list)                       # base text: spread over sections (books, goals, items...)
    for k in by_area['base']:
        by_top[k[0].split('/')[0]].append(k)
    for top, ks in sorted(by_top.items()):
        take('base', ks, max(2, round(30 * len(ks) / len(by_area['base']))))
    take('books', by_area['books'], 20)

    # voice subtitles: per speaker group (as in the earlier sample sheet)
    subs = OrderedDict((k[1], v) for k, v in en.items() if k[0] == 'subtitles')
    spk = json.load(open(os.path.join(D, 'subs_work', 'speakers.json')))
    grp = groups(subs, spk)
    by_g = defaultdict(list)
    for key in subs:
        k = ('subtitles', key)
        if ok(k, 25):
            by_g[grp[key]].append(k)
    for g, ks in sorted(by_g.items()):
        if len(ks) >= 2:
            n = 4 if g in ('TG_HAMMER1', 'TG_APE1', 'TG_GARRETT', 'TTM_DUCHESS', 'TG_GUARD1', 'TG_THIEF1') else 2
            take('subs', ks, n, lambda k, g=g: LABEL.get(g, g))

    # cutscenes: 1-2 cues per file
    for f in sorted(os.listdir(SRT_DONE)):
        en_c = dict(l.rstrip('\n').split('\t', 1) for l in open(os.path.join(SRT_TODO, f), encoding='utf-8') if '\t' in l)
        pl_c = dict(l.rstrip('\n').split('\t', 1) for l in open(os.path.join(SRT_DONE, f), encoding='utf-8') if '\t' in l)
        cand = [n for n in pl_c if len(en_c.get(n, '')) >= 25]
        name = f[:-4].replace('__', '/')
        for n in sorted(rng.sample(cand, min(2 if len(cand) > 10 else 1, len(cand))), key=int):
            m = re.match(r'([^:]{2,20}):\s', pl_c[n])
            rows.append((AREA['srt'], m.group(1) if m else '', f'srt:{name} #{n}',
                         en_c[n].replace(' | ', '\n'), pl_c[n].replace(' | ', '\n')))

    os.makedirs(os.path.dirname(SHEET), exist_ok=True)
    with open(SHEET, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, delimiter=';', quoting=csv.QUOTE_ALL)
        w.writerow(HEADER)
        for i, r in enumerate(rows, 1):
            w.writerow([i, *r, '', '', ''])
    count = defaultdict(int)
    for r in rows:
        count[r[0]] += 1
    print(f'{len(rows)} lines -> {os.path.relpath(SHEET, D)}')
    for a, n in count.items():
        print(f'  {n:4}  {a}')

def apply(path):
    en, pl = load_loc(EN_LOC), load_loc(PL_LOC)
    fixes = OrderedDict()
    if os.path.exists(FIXES):
        for line in open(FIXES, encoding='utf-8'):
            m = LINE.match(line.rstrip('\n'))
            if m:
                fixes[(m.group(1), m.group(2) + (m.group(3) or '').strip())] = m.group(4)
    n_loc = n_srt = 0
    with open(path, encoding='utf-8-sig', newline='') as fh:
        rd = csv.reader(fh, delimiter=';')
        head = next(rd)
        ki, ei, pi, bi = (head.index(h) for h in (HEADER[3], HEADER[4], HEADER[5], HEADER[7]))
        for row in rd:
            better = row[bi].strip() if len(row) > bi else ''
            if not better:
                continue
            key = row[ki]
            m = re.match(r'srt:(\S+) #(\d+)$', key)
            if m:
                f = os.path.join(SRT_DONE, m.group(1).replace('/', '__') + '.tsv')
                lines = open(f, encoding='utf-8').read().split('\n')
                for i, l in enumerate(lines):
                    if l.startswith(m.group(2) + '\t'):
                        lines[i] = m.group(2) + '\t' + ' | '.join(s.strip() for s in better.replace('\r', '').split('\n'))
                open(f, 'w', encoding='utf-8').write('\n'.join(lines))
                n_srt += 1; continue
            m = re.match(r'\[([^\]]+)\] \$(.+)$', key)
            if not m:
                print(f'skipped (unknown key): {key}'); continue
            k0 = (m.group(1), m.group(2))
            old_e, old_p = en.get(k0), pl.get(k0)
            # the same English line with the same Polish elsewhere (repeated subtitles) gets the fix too
            for k in [k for k in en if en[k] == old_e and pl.get(k) == old_p] or [k0]:
                fixes[k] = esc(better)
            n_loc += 1
    with open(FIXES, 'w', encoding='utf-8') as fh:
        fh.write('# Corrections from reviewers (review_sheet.py apply). Applied last, so they win.\n')
        for (s, k), v in fixes.items():
            fh.write(f'[{s}] ${k} = "{v}"\n')
    print(f'{n_loc} text fixes -> {os.path.relpath(FIXES, D)}, {n_srt} cutscene fixes -> srt_work/done/')
    print('Now run ./build.sh')

if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'make':
        make()
    elif len(sys.argv) >= 3 and sys.argv[1] == 'apply':
        apply(sys.argv[2])
    else:
        print(__doc__)
