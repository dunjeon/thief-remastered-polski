"""Apply hand-made Polish translations onto a built loc file.

Usage: python3 -I tools/apply_overrides.py <loc_in> <overrides.txt> [more_overrides.txt ...] <loc_out>
Override lines look like:  [section] $key <variant> = "value"   (value already loc-escaped)
Checks that {} / {{ }} / %d placeholders match the English original.
"""
import re, sys

*srcs, out = sys.argv[1:]
loc_in, override_files = srcs[0], srcs[1:]
PH = re.compile(r'%[-0-9.]*[a-zA-Z]|\{\{.*?\}\}|\{[^{}]*\}')
LINE = re.compile(r'^\[([^\]]+)\]\s+\$(\S+)(\s*<[^>]*>)?\s*=\s*"(.*)"\s*$')

ov = {}
for f in override_files:
    for n, line in enumerate(open(f, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'):
            continue
        m = LINE.match(line)
        if not m:
            sys.exit(f'{f}:{n}: cannot parse: {line}')
        key = (m.group(1).lower(), m.group(2).lower() + (m.group(3) or '').strip())
        ov[key] = m.group(4)

used, problems, outlines, sec = set(), [], [], None
for line in open(loc_in, encoding='utf-8'):
    line = line.rstrip('\n')
    if line.startswith('['):
        sec = line.strip('[]').lower(); outlines.append(line); continue
    m = re.match(r'(\$(\S+)(\s*<[^>]*>)?\s*=\s*)"(.*)"\s*$', line)
    if m and sec:
        key = (sec, m.group(2).lower() + (m.group(3) or '').strip())
        if key in ov:
            new = ov[key]
            if sorted(PH.findall(new)) != sorted(PH.findall(m.group(4))):
                problems.append(f'placeholder mismatch {key}: {m.group(4)!r} -> {new!r}')
            if re.search(r'(?<!\\)"', new):
                problems.append(f'unescaped quote {key}: {new!r}')
            line = f'{m.group(1)}"{new}"'
            used.add(key)
    outlines.append(line)

missing = set(ov) - used
for k in sorted(missing):
    problems.append(f'override key not found in loc file: {k}')
open(out, 'w', encoding='utf-8').write('\n'.join(outlines) + '\n')
print(f'applied {len(used)} of {len(ov)} overrides')
for p in problems:
    print('PROBLEM:', p)
sys.exit(1 if problems else 0)
