"""Quality checks for the Polish voice subtitles.

  python3 -I tools/check_subs.py            -> prints report, writes review/subtitle_checks.txt
(The reviewer sheet for all areas is made by review_sheet.py.)
"""
import os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
from subs_tool import load_subs, groups, is_caption

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root
W = os.path.join(D, 'subs_work')
en = load_subs(os.path.join(W, 'loc_english_ref.txt'))
spk = json.load(open(os.path.join(W, 'speakers.json')))
grp = groups(en, spk)
pl = {}
for line in open(os.path.join(D, 'translations', 'subs_pl.txt'), encoding='utf-8'):
    m = re.match(r'\[subtitles\] \$(\S+) = "(.*)"$', line.rstrip('\n'))
    if m:
        pl[m.group(1)] = m.group(2)

FEMALE = {'TG_SV2', 'TG_OPERA2', 'TTM_DUCHESS', 'TTM_FISHWOMAN'}
NEUTRAL = {'TTM_CULTIST2'}
issues = defaultdict(list)

ENGLISH = re.compile(r"\b(the|and|you|your|what|is|are|this|that|with|have|he's|it's|I'm|don't|of|for|thief|guard|here|there)\b", re.I)
for k, e in en.items():
    p = pl.get(k)
    if p is None:
        issues['missing'].append((k, e, '')); continue
    g = grp[k]
    # 1. leftover English (identical text, or common English words)
    if p == e:
        # identical is fine for grunts/screams ("Aaargh!"); flag only real English words
        if ENGLISH.search(e) or re.search(r'\b(?:help|stop|die|halt|thief|who|where|get|come)\b', e, re.I):
            issues['identical_to_english'].append((k, e, p))
    elif ENGLISH.search(re.sub(r'\b[Tt]affer\w*', '', p)):
        issues['english_words'].append((k, e, p))
    # 2. length
    if len(p) > 60 and len(p) > 1.5 * len(e):
        issues['much_longer'].append((k, e, p))
    if len(p) > 380:
        issues['very_long_line'].append((k, e, p))
    # 3. punctuation
    if '  ' in p.replace('\\n', ''):
        issues['double_space'].append((k, e, p))
    if re.search(r'\s[,.!?;:](?!\.)', p) and not re.search(r'\s\.\.\.', p):
        issues['space_before_punct'].append((k, e, p))
    if p.count('„') != p.count('”'):
        issues['unbalanced_quotes'].append((k, e, p))
    if p.count('(') != p.count(')') or p.count('[') != p.count(']'):
        issues['unbalanced_brackets'].append((k, e, p))
    ee, pe = e.rstrip()[-1:], p.rstrip()[-1:]
    if ee in '?!' and pe not in '?!' and not p.rstrip().endswith('...'):
        issues['end_punct_differs'].append((k, e, p))
    if e.count('\\n') != p.count('\\n'):
        issues['newline_count_differs'].append((k, e, p))
    if re.search(r'[Ѐ-ӿͰ-Ͽ]', p):
        issues['cyrillic_greek'].append((k, e, p))
    # 4. gender of the speaker's own past-tense verbs
    if g in FEMALE and re.search(r'\w(?:łem|łbym|em\s+się|łżem)\b', p) and not re.search(r'\b(?:jem|sem|dziem)\b', p):
        if re.search(r'\w+łem\b|\w+łbym\b', p):
            issues['female_speaker_masculine_form'].append((k, e, p))
    if g not in FEMALE and g not in NEUTRAL and re.search(r'\w+łam\b|\w+łabym\b', p):
        issues['male_speaker_feminine_form'].append((k, e, p))
    if g in NEUTRAL and re.search(r'\w+(?:łem|łam|łbym|łabym)\b', p):
        issues['neutral_speaker_gendered_form'].append((k, e, p))

# 5. terminology consistency
TERMS = [
    (r'Hammerit|Młotowc|Młotodzierżc', 'Hammerite spelling (expect Młotodzierżca/Młot)', r'Hammerit|Młotowc'),
    (r'Trickster|Szachraj|Oszust', 'Trickster (expect Szachraj)', r'Trickster|Oszust'),
    (r'Reuben|Ruben|Rueben', 'Rueben spelling (expect Rueben)', r'Reuben|Ruben\b'),
    (r'Garret[a-ząęłóśźż]*|Garrecie', 'Garrett vocative (expect Garretcie)', r'Garrecie'),
    (r'Dayport|Dzienn[a-z]* Port', 'Dayport (expect Dzienny Port)', r'Dayport'),
    (r'Shalebridge|Przedmo|Łupkow', 'Shalebridge (expect Przedmoście)', r'Shalebridge|Łupkow[a-z]* Most'),
    (r'[Tt]affer|TAFFER|[Łł]acher|ŁACHER', 'taffer (expect łacher)', r'[Tt]affer|TAFFER'),
    (r'Cragscleft|Rozpadlin', 'Cragscleft (expect Rozpadliny)', r'Cragscleft'),
    (r'burrick|bełkotliwc', 'burrick (expect bełkotliwiec)', r'burrick'),
    (r'Cutty|Kusy|Kusego|Kusem', 'Cutty (expect Kusy)', r'Cutty'),
    (r'Keeper|Strażni', 'Keeper (expect Strażnik)', r'Keeper'),
]
for _, label, bad in TERMS:
    for k, p in pl.items():
        if re.search(bad, p):
            issues['term: ' + label].append((k, en[k], p))
# Same English line inside one speaker group translated differently? (expected, they're expanded) -> check
# same English line across different groups with different Polish (only short/generic lines matter)
by_en = defaultdict(set)
for k, p in pl.items():
    if not is_caption(en[k]):
        by_en[en[k]].add(p)
variants = [(e, ps) for e, ps in by_en.items() if len(ps) > 2 and len(e) > 12]

out = []
total = sum(len(v) for v in issues.values())
out.append(f'Subtitle checks: {len(pl)} of {len(en)} entries translated, {total} flagged items\n')
for name in sorted(issues):
    out.append(f'== {name}: {len(issues[name])}')
    for k, e, p in issues[name][:60]:
        out.append(f'  {k} [{grp[k]}]\n    EN: {e}\n    PL: {p}')
    out.append('')
out.append(f'== same English line, 3+ different Polish versions (FYI, usually fine): {len(variants)}')
for e, ps in variants[:40]:
    out.append(f'  EN: {e}')
    for p in sorted(ps):
        out.append(f'    PL: {p}')
os.makedirs(os.path.join(D, 'review'), exist_ok=True)
open(os.path.join(D, 'review', 'subtitle_checks.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(out[0])
for name in sorted(issues):
    print(f'  {name:45} {len(issues[name])}')
print(f'  {"FYI: lines with 3+ Polish variants":45} {len(variants)}')
