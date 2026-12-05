"""Polish translation of the Vault (the in-game museum, t1vault.kpf).

The Vault text lives in vault/*.json inside t1vault.kpf, one copy for all languages (the game
has no per-language Vault text), so the Polish version replaces the English JSON files.

  python3 -I tools/vault_tool.py export <t1vault.kpf> <loc_pl.txt> <loc_en.txt> <todo.tsv>
      Writes every title/description that still needs a translation as  EN<TAB>  lines.
  python3 -I tools/vault_tool.py build  <t1vault.kpf> <loc_pl.txt> <loc_en.txt> <vault_pl.tsv> <outdir>
      Writes <outdir>/vault/*.json with the Polish text. Fails if anything is untranslated.

Translation table (translations/vault_pl.tsv):  KEY<TAB>PL, one per line, '# ' comment lines.
KEY is the first 12 hex digits of the SHA-1 of the English text (after the rules below), so the
repository holds no English game text; `export` writes the English next to each key for translators.
  python3 -I tools/vault_tool.py export ... <todo.tsv> [vault_pl.tsv]
      With the table given, lists everything (translated or not) as  KEY<TAB>EN<TAB>PL.
  - Digit runs are placeholders: "Prima Guide - Chapter #" covers every chapter; the Polish
    side must contain the same number of '#' (or '{-}', which drops that number).
  - Unused-voice descriptions start with the sound file name ("sg1alma1.wav. ..."); that prefix
    is kept as is and only the rest is looked up.
  - Unused-voice titles (quoted lines) come from the game's Polish subtitles, found by the
    sound file name ($SG1ALMA1 for sg1alma1.wav); the table can override them.
  - A quoted voice line at the end of a description is replaced the same way; the table then
    only holds the sentence before it, with {line} marking where the Polish line goes.
"""
import hashlib, json, os, re, struct, sys, zipfile

WAV = re.compile(r'^([\w\-]+\.wav\.?\s*)', re.I)
DIGITS = re.compile(r'\d+')
QUOTED_END = re.compile(r'^(.*\S)\s+"[^"]+"?\s*$', re.S)   # last quoted part = the voice line
IMAGE_NAME = re.compile(r"^Image Name '?([^']*?)'?\.\s*(?=[A-Z]|$)")
LOCLINE = re.compile(r'\s*(?:\[\w+\]\s*)?(\$\w+)\s*=\s*"(.*)"\s*$')

def read_loc(path):
    out = {}
    for line in open(path, encoding='utf-8-sig'):
        m = LOCLINE.match(line)
        if m:
            out[m.group(1).upper()] = m.group(2).replace('\\"', '"')
    return out

def original_tail(kpf):
    """If the Polish patch is installed in this game, the original Vault JSON entries from its
    backup (polski_kopia_zapasowa/skarbiec_koniec.bin: local file entries + central directory)."""
    b = os.path.join(os.path.dirname(os.path.abspath(kpf)), 'polski_kopia_zapasowa', 'skarbiec_koniec.bin')
    if not os.path.isfile(b):
        sys.exit('t1vault.kpf already holds the Polish Vault and its backup is missing; '
                 'verify the game files in Steam first')
    data, out, p = open(b, 'rb').read(), {}, 0
    while data[p:p + 4] == b'PK\x03\x04':
        flags, method = struct.unpack('<HH', data[p + 6:p + 10])
        csize, _, nlen, elen = struct.unpack('<LLHH', data[p + 18:p + 30])
        name = data[p + 30:p + 30 + nlen].decode('utf-8')
        start = p + 30 + nlen + elen
        if method != 0 or flags & 8:
            sys.exit('unexpected entry in the Vault backup: ' + name)
        out[name] = data[start:start + csize]
        p = start + csize
    return out

def vault_files(kpf):
    """English vault/*.json from the game (or from the patch backup if the game is patched)."""
    with zipfile.ZipFile(kpf) as z:
        files = {n: z.read(n) for n in z.namelist() if n.startswith('vault/') and n.endswith('.json')}
    if 'Concept Art / General Art' not in files['vault/defs.json'].decode('utf-8'):
        files.update(original_tail(kpf))
    for n in sorted(files):
        if not n.endswith('vault_schema.json'):
            yield n, files[n]

def template(s):
    return DIGITS.sub('#', s)

def holes(tpl):
    return tpl.count('#') + tpl.count('{-}')

def fill(tpl_pl, src):
    """Put the source's numbers into the '#' places in order; '{-}' drops a number
    (for wording like "mid 1990s" -> "połowa lat dziewięćdziesiątych")."""
    nums = DIGITS.findall(src)
    if holes(tpl_pl) != len(nums):
        raise ValueError(f'placeholder count differs: {src!r} -> {tpl_pl!r}')
    it = iter(nums)
    return re.sub(r'#|\{-\}', lambda m: next(it) if m.group() == '#' else (next(it), '')[1], tpl_pl)

def key(tpl):
    return hashlib.sha1(tpl.encode('utf-8')).hexdigest()[:12]

def pl_quote(s):
    return f'„{s}”'

class Translator:
    def __init__(self, loc_pl, loc_en, table=None):
        self.pl, self.en = read_loc(loc_pl), read_loc(loc_en)
        self.table = {}
        if table:
            for i, line in enumerate(open(table, encoding='utf-8'), 1):
                line = line.rstrip('\n')
                if not line or line.startswith('#'):
                    continue
                k, _, pl = line.partition('\t')
                if not re.fullmatch(r'[0-9a-f]{12}', k) or not pl:
                    sys.exit(f'{table}:{i}: expected KEY<TAB>Polish')
                if k in self.table and self.table[k] != pl:
                    sys.exit(f'{table}:{i}: duplicate key with a different translation')
                self.table[k] = pl
        self.missing = {}
        self.seen = {}                            # template -> first file, for export

    def voice_line(self, item):
        """Polish subtitle for an unused voice line, or None."""
        snd = item.get('sound')
        if not snd:
            return None
        key = '$' + os.path.splitext(os.path.basename(snd))[0].upper()
        pl = self.pl.get(key)
        if pl and pl != self.en.get(key):
            return pl
        return None

    def text(self, s, where, line=None):
        if not s.strip():
            return s
        m = WAV.match(s)
        prefix, rest = (m.group(1), s[m.end():]) if m else ('', s)
        im = IMAGE_NAME.match(rest)
        if im:                                    # "Image Name 'file.jpg'." -> keep the file name
            prefix, rest = f"Nazwa pliku: '{im.group(1)}'. ", rest[im.end():]
            if not rest.strip():
                return prefix.rstrip()
        if not rest:
            return s
        q = QUOTED_END.match(rest) if line else None
        if q:
            t = template(q.group(1)).rstrip() + ' {line}'
            self.seen.setdefault(t, where)
            if key(t) in self.table:
                return prefix + fill(self.table[key(t)], q.group(1)).replace('{line}', pl_quote(line))
            self.missing.setdefault(t, where)
            return s
        t = template(rest)
        self.seen.setdefault(t, where)
        if key(t) in self.table:
            return prefix + fill(self.table[key(t)], rest)
        self.missing.setdefault(t, where)
        return s

    def item(self, o, where):
        if isinstance(o, list):
            for x in o:
                self.item(x, where)
            return
        if not isinstance(o, dict):
            return
        title = o.get('title')
        vl = self.voice_line(o)
        if isinstance(title, str):
            vl_title = vl if title[:1] in '"\'' else None
            if vl_title and key(template(title)) not in self.table:
                o['title'] = pl_quote(vl_title)
            else:
                o['title'] = self.text(title, where)
        if isinstance(o.get('description'), str):
            o['description'] = self.text(o['description'], where, vl)
        if isinstance(o.get('items'), list):
            self.item(o['items'], where)

def translate_all(kpf, tr):
    out = {}
    for name, data in vault_files(kpf):
        doc = json.loads(data)
        tr.item(doc, name)                        # some files are folders with their own title
        out[name] = doc
    return out

def export(kpf, loc_pl, loc_en, todo, table=None):
    tr = Translator(loc_pl, loc_en, table)
    translate_all(kpf, tr)
    with open(todo, 'w', encoding='utf-8') as f:
        f.write('# KEY<TAB>EN<TAB>PL   (# = number placeholder; copy KEY<TAB>PL into translations/vault_pl.tsv)\n')
        last = None
        for t, where in tr.seen.items():
            pl = tr.table.get(key(t), '')
            if table is None and pl:
                continue
            if where != last:
                f.write(f'# --- {where}\n'); last = where
            f.write(f'{key(t)}\t{t}\t{pl}\n')
    print(f'{len(tr.missing)} strings untranslated -> {todo}')

def build(kpf, loc_pl, loc_en, table, outdir):
    tr = Translator(loc_pl, loc_en, table)
    docs = translate_all(kpf, tr)
    if tr.missing:
        for t, where in list(tr.missing.items())[:20]:
            print(f'  untranslated ({where}): {t!r}')
        sys.exit(f'{len(tr.missing)} vault strings untranslated')
    for name, doc in docs.items():
        dst = os.path.join(outdir, *name.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(doc, f, ensure_ascii=False, indent='\t')
            f.write('\n')
    print(f'vault: {len(docs)} JSON files -> {os.path.join(outdir, "vault")}')

if __name__ == '__main__':
    cmd, args = sys.argv[1], sys.argv[2:]
    {'export': export, 'build': build}[cmd](*args)
