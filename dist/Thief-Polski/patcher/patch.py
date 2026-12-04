#!/usr/bin/env python3
"""Polish translation installer for Thief: The Dark Project Remastered (Linux / Steam Deck / any OS with Python 3).

  python3 patch.py install [GAME_DIR]
  python3 patch.py restore [GAME_DIR]

The translation uses the game's Portuguese language slot (the game has a fixed language list),
so after installing choose  Options > Language > Polski.
"""
import glob, os, re, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), 'dane')
GAME_NAME = 'Thief The Dark Project Remastered'
STEAM_APPID = '4200960'
LOC = 'localization/loc_portuguese.txt'
BACKUP = 'polski_kopia_zapasowa'
MAPLIST = 'mapy_dodane.txt'             # map files we added under <game>/res          # folder inside the game dir

def say(pl, en):
    print(f'{pl}\n  ({en})')

def fail(pl, en):
    say('BŁĄD: ' + pl, 'ERROR: ' + en)
    sys.exit(1)

# ---------- locate the game ----------
def steam_roots():
    home = os.path.expanduser('~')
    cands = [os.path.join(home, p) for p in (
        '.local/share/Steam', '.steam/steam', '.steam/root', '.steam/debian-installation',
        '.var/app/com.valvesoftware.Steam/.local/share/Steam', 'snap/steam/common/.local/share/Steam',
        'Library/Application Support/Steam')]
    cands += [r'C:\Program Files (x86)\Steam', r'C:\Program Files\Steam']
    roots = []
    for c in cands:
        vdf = os.path.join(c, 'steamapps', 'libraryfolders.vdf')
        if os.path.isfile(vdf):
            roots.append(c)
            for p in re.findall(r'"path"\s+"([^"]+)"', open(vdf, encoding='utf-8', errors='replace').read()):
                roots.append(p.replace('\\\\', '\\'))
    seen, out = set(), []
    for r in roots:
        k = os.path.realpath(r)
        if k not in seen:
            seen.add(k); out.append(r)
    return out

def find_game(arg):
    if arg:
        if os.path.isfile(os.path.join(arg, 'base.kpf')):
            return arg
        fail(f'W folderze "{arg}" nie ma pliku base.kpf.', f'No base.kpf in "{arg}".')
    for r in steam_roots():
        g = os.path.join(r, 'steamapps', 'common', GAME_NAME)
        if os.path.isfile(os.path.join(g, 'base.kpf')):
            return g
    say('Nie znaleziono gry automatycznie. Podaj ścieżkę do folderu gry (tego z plikiem base.kpf):',
        'Game not found automatically. Enter the game folder path (the one containing base.kpf):')
    p = input('> ').strip().strip('"').strip("'")
    if not p:
        sys.exit(1)
    return find_game(os.path.expanduser(p))

def config_files(game):
    """kexengine.cfg locations (Proton prefix on Linux, Saved Games on Windows)."""
    out = []
    steamapps = os.path.dirname(os.path.dirname(os.path.abspath(game)))
    out += glob.glob(os.path.join(steamapps, 'compatdata', STEAM_APPID, 'pfx', 'drive_c', 'users', '*',
                                  'Saved Games', 'Nightdive Studios', 'Thief Remastered', 'kexengine.cfg'))
    if os.name == 'nt':
        out.append(os.path.join(os.path.expanduser('~'), 'Saved Games', 'Nightdive Studios', 'Thief Remastered', 'kexengine.cfg'))
    return [c for c in out if os.path.isfile(c)]

def game_running():
    try:
        if os.name == 'nt':
            r = subprocess.run(['tasklist'], capture_output=True, text=True)
        else:
            r = subprocess.run(['ps', '-A', '-o', 'comm='], capture_output=True, text=True)
        return 'thief1remast' in r.stdout.lower()
    except OSError:
        return False

# ---------- zip editing ----------
def rewrite_kpf(kpf, replace, remove=()):
    """Rewrite kpf with entries in `replace` (name -> bytes) set and names in `remove` dropped.
    Unchanged entries keep their compression method (mostly 'stored')."""
    free = shutil.disk_usage(os.path.dirname(kpf)).free
    if free < os.path.getsize(kpf) + 50_000_000:
        fail('Za mało miejsca na dysku (potrzeba ok. 650 MB wolnego).', 'Not enough disk space (~650 MB free needed).')
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(kpf), suffix='.tmp')
    os.close(fd)
    try:
        with zipfile.ZipFile(kpf) as zin, zipfile.ZipFile(tmp, 'w', allowZip64=True) as zout:
            names = set()
            for info in zin.infolist():
                if info.filename in replace or info.filename in remove:
                    continue
                names.add(info.filename)
                ni = zipfile.ZipInfo(info.filename, info.date_time)
                ni.compress_type, ni.external_attr = info.compress_type, info.external_attr
                with zin.open(info) as src, zout.open(ni, 'w', force_zip64=info.file_size > 0x7fffffff) as dst:
                    shutil.copyfileobj(src, dst, 1 << 20)
            for name, data in replace.items():
                zout.writestr(zipfile.ZipInfo(name, (2026, 12, 4, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(tmp) as z:
            if z.testzip() is not None:
                raise RuntimeError('archive test failed')
        os.replace(tmp, kpf)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)

def data_files(sub):
    root = os.path.join(DATA, sub)
    for dp, _, fs in os.walk(root):
        for f in fs:
            full = os.path.join(dp, f)
            yield os.path.relpath(full, DATA).replace(os.sep, '/'), full

# ---------- install / restore ----------
def install(game):
    kpf = os.path.join(game, 'base.kpf')
    bdir = os.path.join(game, BACKUP)
    os.makedirs(bdir, exist_ok=True)
    say(f'Gra: {game}', f'Game: {game}')

    with zipfile.ZipFile(kpf) as z:
        cur = z.read(LOC)
        existing = set(z.namelist())
    new_loc = open(os.path.join(DATA, LOC), 'rb').read()
    fonts = {name: open(p, 'rb').read() for name, p in data_files('books')}

    # back up the original Portuguese text (only if the archive is not already patched)
    if b'name = "Polski"' not in cur:
        open(os.path.join(bdir, 'loc_portuguese.txt'), 'wb').write(cur)
        open(os.path.join(bdir, 'fonty_dodane.txt'), 'w').write('\n'.join(n for n in fonts if n not in existing))
    with zipfile.ZipFile(kpf) as z:
        same = cur == new_loc and all(n in existing and z.read(n) == d for n, d in fonts.items())
    if same:
        say('base.kpf jest już aktualny.', 'base.kpf is already up to date.')
    else:
        say('Aktualizuję base.kpf (to może potrwać minutę)...', 'Updating base.kpf (may take a minute)...')
        rewrite_kpf(kpf, {LOC: new_loc, **fonts})
        say('base.kpf zaktualizowany.', 'base.kpf updated.')

    # cutscene subtitles (loose files)
    n = 0
    for rel, src in data_files('movies'):
        dst = os.path.join(game, *rel.split('/'))
        if not os.path.isdir(os.path.dirname(dst)):
            continue
        if os.path.isfile(dst):
            old = open(dst, 'rb').read()
            if old == open(src, 'rb').read():
                continue
            if 'ł'.encode() not in old and 'ę'.encode() not in old:      # original Portuguese file
                b = os.path.join(bdir, *rel.split('/'))
                os.makedirs(os.path.dirname(b), exist_ok=True)
                open(b, 'wb').write(old)
        shutil.copyfile(src, dst); n += 1
    say(f'Napisy w filmach: zaktualizowano {n} plików.', f'Cutscene subtitles: {n} file(s) updated.')

    # mission maps: loose files in <game>/res, which the game reads before its HD map pack
    listf = os.path.join(bdir, MAPLIST)
    added = set(l for l in open(listf).read().split('\n') if l) if os.path.isfile(listf) else set()
    n = 0
    for rel, src in data_files('res'):
        dst = os.path.join(game, *rel.split('/'))
        data = open(src, 'rb').read()
        if os.path.isfile(dst):
            if open(dst, 'rb').read() == data:
                continue
            if rel not in added:                      # a file that is not ours: keep a copy
                b = os.path.join(bdir, *rel.split('/'))
                os.makedirs(os.path.dirname(b), exist_ok=True)
                shutil.copyfile(dst, b)
        else:
            added.add(rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(data); n += 1
    open(listf, 'w').write('\n'.join(sorted(added)))
    say(f'Mapy misji: zaktualizowano {n} plików.', f'Mission maps: {n} file(s) updated.')

    # select the language
    for cfg in config_files(game):
        t = open(cfg, encoding='utf-8', errors='replace').read()
        if re.search(r'^seta g_language "pt"', t, re.M):
            continue
        shutil.copyfile(cfg, os.path.join(bdir, 'kexengine.cfg'))
        t2, k = re.subn(r'^seta g_language "[^"]*"', 'seta g_language "pt"', t, flags=re.M)
        if k:
            open(cfg, 'w', encoding='utf-8', newline='').write(t2)
            say('Ustawiono język gry na Polski.', 'Game language set to Polski.')
    say('\nGOTOWE! Jeśli gra nie jest po polsku: Ustawienia (Options) > Język (Language) > Polski.',
        'DONE! If the game is not in Polish: Options > Language > Polski.')

def restore(game):
    kpf = os.path.join(game, 'base.kpf')
    bdir = os.path.join(game, BACKUP)
    orig = os.path.join(bdir, 'loc_portuguese.txt')
    if not os.path.isfile(orig):
        fail('Brak kopii zapasowej. Użyj w Steam: Właściwości > Zainstalowane pliki > Sprawdź spójność plików.',
             'No backup found. Use Steam: Properties > Installed Files > Verify integrity of game files.')
    added = []
    af = os.path.join(bdir, 'fonty_dodane.txt')
    if os.path.isfile(af):
        added = [l for l in open(af).read().split('\n') if l]
    say('Przywracam oryginalny base.kpf...', 'Restoring original base.kpf...')
    rewrite_kpf(kpf, {LOC: open(orig, 'rb').read()}, remove=set(added))
    n = 0
    mdir = os.path.join(bdir, 'movies')
    for dp, _, fs in os.walk(mdir):
        for f in fs:
            src = os.path.join(dp, f)
            shutil.copyfile(src, os.path.join(game, 'movies', os.path.relpath(src, mdir))); n += 1
    # mission maps: remove ours, put back anything we replaced, prune empty folders
    listf = os.path.join(bdir, MAPLIST)
    if os.path.isfile(listf):
        for rel in (l for l in open(listf).read().split('\n') if l):
            f = os.path.join(game, *rel.split('/'))
            if os.path.isfile(f):
                os.remove(f)
    rb = os.path.join(bdir, 'res')
    for dp, _, fs in os.walk(rb):
        for f in fs:
            src = os.path.join(dp, f)
            dst = os.path.join(game, 'res', os.path.relpath(src, rb))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
    res = os.path.join(game, 'res')
    for dp, _, _ in sorted(os.walk(res), key=lambda w: -len(w[0])):
        if not os.listdir(dp):
            os.rmdir(dp)
    cfgb = os.path.join(bdir, 'kexengine.cfg')
    m = os.path.isfile(cfgb) and re.search(r'^seta g_language "([^"]*)"', open(cfgb, encoding='utf-8', errors='replace').read(), re.M)
    lang = m.group(1) if m and m.group(1) != 'pt' else 'en'
    for cfg in config_files(game):
        t = open(cfg, encoding='utf-8', errors='replace').read()
        t2 = re.sub(r'^seta g_language "pt"', f'seta g_language "{lang}"', t, flags=re.M)
        if t2 != t:
            open(cfg, 'w', encoding='utf-8', newline='').write(t2)
    shutil.rmtree(bdir)
    say(f'Przywrócono oryginał ({n} plików napisów). Przywrócono poprzedni język.',
        f'Original restored ({n} subtitle files). Previous language restored.')

def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('install', 'restore'):
        print(__doc__); sys.exit(2)
    if game_running():
        fail('Najpierw zamknij grę.', 'Close the game first.')
    game = find_game(sys.argv[2] if len(sys.argv) > 2 else None)
    (install if sys.argv[1] == 'install' else restore)(game)

if __name__ == '__main__':
    main()
