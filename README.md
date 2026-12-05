# Thief: The Dark Project Remastered — Polska wersja językowa / Polish translation

**[Polski](#polski)** · **[English](#english)**

Nieoficjalne tłumaczenie tekstów gry *Thief: The Dark Project Remastered* (Nightdive Studios) na język polski,
z instalatorem dla Windows i Linuksa / Steam Decka.
Unofficial Polish text translation of *Thief: The Dark Project Remastered* (Nightdive Studios),
with an installer for Windows and Linux / Steam Deck.

<p align="center">
  <img src="docs/screenshots/menu_glowne.jpg" alt="Menu główne gry po polsku / Main menu in Polish" width="800">
</p>

---

## Polski

### Co jest przetłumaczone

| Część gry | Stan |
| --- | --- |
| Menu, opcje, osiągnięcia, podpowiedzi | ✅ gotowe |
| Napisy do dialogów (4253 kwestie) | ✅ gotowe |
| Książki, listy, zwoje, zadania misji, nazwy przedmiotów | ✅ gotowe, także misje 21–24 |
| Napisy w filmach i odprawach (27 filmów) | ✅ gotowe, także kampania „Zmatowiałe Zwierciadło” i cytaty wyświetlane na początku odpraw |
| Skarbiec (muzeum w menu: opisy grafik, nagrań i filmów) | ✅ gotowe |
| Ekran ostrzeżenia o nadwrażliwości na światło (przy starcie gry) | ✅ gotowe |
| Polskie litery w czcionkach książek | ✅ gotowe: oryginalne czcionki gry (pismo odręczne i kaligrafia) uzupełnione o polskie litery |
| Głosy | ❌ pozostają angielskie |
| Napisy wtopione w obraz filmów (np. nazwy miejsc na mapach w odprawach) | ❌ pozostają angielskie (są częścią nagrania wideo) |
| Napisy na mapach misji | ✅ polskie mapy od [raven4444](https://github.com/raven4444/thief-tdp-remastered-pl) (misje 1–7, 10–13, 15–18; mapy misji 8, 9 i 14 nie mają napisów) oraz nasze mapy kampanii „Zmatowiałe Zwierciadło” (misje 21–24, robione skryptem `tools/map_tool.py`) |

#### Jak to wygląda w grze

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/zadania.jpg" alt="Zadania misji po polsku"></td>
    <td width="50%"><img src="docs/screenshots/ekwipunek.jpg" alt="Wybór broni i strzał po polsku"></td>
  </tr>
  <tr>
    <td align="center">✅ <em>Zadania misji i menu</em></td>
    <td align="center">✅ <em>Nazwy broni i strzał</em></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/ksiazka_list.jpg" alt="List Cedryka w odręcznej czcionce gry z polskimi literami"></td>
    <td><img src="docs/screenshots/ksiazka_kaligrafia.jpg" alt="Dziennik Młotodzierżcy w kaligraficznej czcionce gry z polskimi literami"></td>
  </tr>
  <tr>
    <td align="center">✅ <em>Listy: oryginalne pismo odręczne z polskimi literami</em></td>
    <td align="center">✅ <em>Księgi: oryginalna kaligrafia z polskimi literami</em></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/napisy_film.jpg" alt="Polskie napisy w filmie wprowadzającym"></td>
    <td><img src="docs/screenshots/mapa.jpg" alt="Mapa posiadłości Bafforda z polskimi napisami"></td>
  </tr>
  <tr>
    <td align="center">✅ <em>Napisy w filmach</em> (głos pozostaje angielski)</td>
    <td align="center">✅ <em>Mapy misji z polskimi napisami</em> (kampania podstawowa: mapy raven4444)</td>
  </tr>
  <tr>
    <td colspan="2"><img src="docs/screenshots/mapa_ttm_przed_po.jpg" alt="Fragment mapy Dziennego Portu: oryginał i wersja polska"></td>
  </tr>
  <tr>
    <td colspan="2" align="center">✅ <em>Nasze mapy misji 21–24: oryginał (po lewej) i spolszczenie (po prawej), w pełnej rozdzielczości</em></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/mapa_ttm.jpg" alt="Mapa Dziennego Portu z polskimi napisami"></td>
    <td><img src="docs/screenshots/ostrzezenie.jpg" alt="Polski ekran ostrzeżenia przy starcie gry"></td>
  </tr>
  <tr>
    <td align="center">✅ <em>Dzienny Port (misja 22), cała strona mapy</em></td>
    <td align="center">✅ <em>Ekran ostrzeżenia przy starcie gry</em></td>
  </tr>
</table>

<sub>Księgi, mapy misji 21–24 i ekran ostrzeżenia są wygenerowane z plików spolszczenia skryptem <code>tools/readme_images.py</code> (tekst, czcionki i mapy z instalatora, tło z gry), więc zawsze pokazują aktualną wersję. Pozostałe obrazy to zrzuty ekranu z gry.</sub>

Tłumaczenie nie zostało jeszcze w całości sprawdzone przez wielu graczy — [pomóż je poprawić](#jak-pomóc).

### Wymagania

- Thief: The Dark Project Remastered ze Steama (Windows, Linux przez Proton albo Steam Deck).
- ok. 650 MB wolnego miejsca na dysku z grą (na czas instalacji).
- Linux / Steam Deck: `python3` (jest w praktycznie każdej dystrybucji i na Steam Decku).

### Instalacja — Windows

1. Pobierz **`Thief-Polski.zip`** ze strony **[Releases](https://github.com/dunjeon/thief-remastered-polski/releases/latest)**.
2. **Zamknij grę.**
3. Rozpakuj archiwum w dowolne miejsce (np. na Pulpit).
4. Kliknij dwukrotnie **`ZAINSTALUJ.bat`**.
   - Jeśli pojawi się niebieskie okno „System Windows ochronił ten komputer”:
     kliknij **„Więcej informacji”**, a potem **„Uruchom mimo to”**.
5. Uruchom grę. Język przełącza się sam; jeśli nie: **Ustawienia → Język → Polski** (w angielskiej wersji menu: *Options → Language*).

### Instalacja — Linux

1. Pobierz i rozpakuj `Thief-Polski.zip`, **zamknij grę**.
2. W terminalu, w rozpakowanym folderze:
   ```bash
   bash zainstaluj_linux.sh
   ```
3. Uruchom grę. Jeśli trzeba: **Ustawienia → Język → Polski** (w angielskiej wersji menu: *Options → Language*).

### Instalacja — Steam Deck

1. Przełącz Decka w **tryb pulpitu** (przycisk Steam → Zasilanie → Przełącz na pulpit).
2. Pobierz `Thief-Polski.zip` przeglądarką i rozpakuj go (prawy przycisk → *Extract → Extract archive here*).
3. Otwórz rozpakowany folder w menedżerze plików Dolphin, kliknij prawym przyciskiem w puste miejsce
   → **Open Terminal Here** i wpisz:
   ```bash
   bash zainstaluj_linux.sh
   ```
4. Wróć do trybu gry i uruchom Thiefa.

### Gra w innym folderze

Instalator sam szuka gry we wszystkich bibliotekach Steama. Jeśli jej nie znajdzie, zapyta o folder
(w Windows pokaże okno wyboru folderu) — wskaż folder, w którym jest plik `base.kpf`.
Folder można też podać od razu:

```bash
bash zainstaluj_linux.sh "/ścieżka/do/Thief The Dark Project Remastered"
```

W Windows można przeciągnąć folder gry na plik `ZAINSTALUJ.bat`.

### Po aktualizacji gry

Aktualizacja gry w Steamie albo **„Sprawdź spójność plików”** przywraca oryginalne pliki i usuwa
tłumaczenie. Wystarczy ponownie uruchomić instalator. Ponowne uruchomienie jest zawsze bezpieczne —
jeśli wszystko jest aktualne, instalator niczego nie zmienia.

### Odinstalowanie

- Windows: **`PRZYWROC.bat`**
- Linux / Steam Deck: `bash przywroc_linux.sh`

Przywraca oryginalne pliki i poprzedni język gry. Można też w Steamie:
**Właściwości gry → Zainstalowane pliki → Sprawdź spójność plików**,
ale wtedy polskie mapy zostają w folderze `res` w folderze gry (można go po prostu usunąć).

### Rozwiązywanie problemów

| Problem | Rozwiązanie |
| --- | --- |
| „Najpierw zamknij grę” | Zamknij grę całkowicie (także w Steamie) i uruchom instalator ponownie. |
| „Za mało miejsca na dysku” | Zwolnij ok. 650 MB na dysku, na którym jest gra. |
| Brak dostępu / *Access denied* (Windows) | Kliknij `ZAINSTALUJ.bat` prawym przyciskiem → **Uruchom jako administrator**. |
| Gra jest dalej po angielsku | **Ustawienia → Język → Polski** (w angielskiej wersji menu: *Options → Language*). |
| Brak napisów w filmach lub dialogach | W ustawieniach włącz **„Napisy w przerywnikach”** i **„Napisy do dialogów”**. |
| Antywirus blokuje plik `.bat` | Plik tylko uruchamia skrypt `patcher/patch.ps1`, który można przeczytać w Notatniku. |
| Po aktualizacji gry znów jest angielski | Uruchom instalator ponownie. |

### Dlaczego w menu „Polski” zastępuje portugalski?

Gra ma na stałe wpisaną listę dziewięciu języków i nie da się dodać nowego. Tłumaczenie zajmuje więc
miejsce języka portugalskiego (Brazylia). Dopóki łatka jest zainstalowana, portugalski nie jest dostępny.

<p align="center">
  <img src="docs/screenshots/wybor_jezyka.jpg" alt="Lista języków w ustawieniach gry z pozycją Polski" width="640"><br>
  <em>„Polski” na liście języków (tu w angielskiej wersji menu: Options → Language)</em>
</p>

### Co dokładnie robi instalator

- podmienia tekst języka portugalskiego w pliku `base.kpf` i dodaje do niego czcionki książek z polskimi literami (2 czcionki i 7 plików ustawień),
- podmienia w `base.kpf` portugalski ekran ostrzeżenia wyświetlany przy starcie gry na polski,
- podmienia opisy Skarbca na końcu pliku `t1vault.kpf` (zmieniany jest tylko ok. 0,5 MB na końcu pliku; Skarbiec ma jedną wersję językową, więc po instalacji jest po polsku niezależnie od wybranego języka),
- podmienia 27 plików napisów `*_pt.srt` w folderze `movies`,
- kopiuje polskie mapy misji do folderu `res` w folderze gry (mapy kampanii podstawowej od raven4444 i nasze mapy misji 21–24),
- ustawia język gry na Polski,
- **oryginały zapisuje** w folderze `polski_kopia_zapasowa` w folderze gry
  (instalator dla Windows i dla Linuksa używa tego samego folderu, więc każdy z nich może cofnąć zmiany drugiego).

Instalator niczego nie pobiera z internetu. Z plików gry zawiera tylko ich przerobione wersje: dwie czcionki książek z dodanymi polskimi literami i mapy misji z polskimi napisami.

### Jak pomóc

Najbardziej przydadzą się uwagi do tłumaczenia od osób, które grają po polsku:

1. Pobierz **[`review/arkusz_recenzji.csv`](review/arkusz_recenzji.csv)** i otwórz go w Excelu albo LibreOffice Calc
   (separator: średnik, kodowanie UTF-8).
2. Arkusz zawiera ok. 190 przykładowych zdań (menu, dialogi, książki z misji 21–24, filmy), z oryginałem angielskim.
   Dla każdego wpisz **ocenę 1–5**, a jeśli coś brzmi źle — **lepszą wersję** i ewentualne uwagi.
3. Odeślij plik w zgłoszeniu (*Issue*) albo jako *Pull Request*.

Błąd zauważony w grze? Załóż **[Issue](../../issues)** i podaj: zdanie z gry (najlepiej zrzut ekranu),
misję lub miejsce oraz propozycję poprawki.

Szczegóły dla tłumaczy i programistów są w części [For translators and developers](#for-translators-and-developers) poniżej, a pełny opis projektu w [docs/DESIGN.md](docs/DESIGN.md).

### Licencja i zastrzeżenia

Narzędzia, instalatory i tłumaczenia wykonane w tym projekcie są udostępnione na licencji [MIT](LICENSE).
Licencja nie obejmuje samej gry ani jej oryginalnych tekstów.

Polskie mapy misji pochodzą z projektu [thief-tdp-remastered-pl](https://github.com/raven4444/thief-tdp-remastered-pl) autorstwa raven4444 (licencja MIT). Dziękujemy!
Mapy misji 21–24 robimy sami (`tools/map_tool.py`, `translations/maps_pl.txt`) – korzystajcie śmiało, tak jak my skorzystaliśmy z pracy innych.

Projekt fanowski, niezwiązany z Nightdive Studios, Square Enix ani Eidos. Do gry potrzebna jest legalna kopia gry.
Wszystkie znaki towarowe należą do ich właścicieli.

---

## English

### What is translated

| Part of the game | Status |
| --- | --- |
| Menus, options, achievements, hints | ✅ done |
| Voice subtitles (4,253 lines) | ✅ done |
| Books, letters, scrolls, objectives, item names | ✅ done, including missions 21–24 |
| Cutscene and briefing subtitles (27 videos) | ✅ done, including *The Tarnished Mirror* and the quotes shown at the start of briefings |
| The Vault (museum in the menu: descriptions of art, recordings and videos) | ✅ done |
| Photosensitivity warning screen (at game start) | ✅ done |
| Polish letters in book fonts | ✅ done: the game's own book fonts (handwriting and calligraphy) with Polish letters added |
| Voices | ❌ stay English |
| Text drawn into the videos (e.g. place names on briefing maps) | ❌ stays English (part of the video itself) |
| Lettering on mission maps | ✅ Polish maps by [raven4444](https://github.com/raven4444/thief-tdp-remastered-pl) (missions 1–7, 10–13, 15–18; the maps of missions 8, 9 and 14 have no lettering), plus our own maps for *The Tarnished Mirror* (missions 21–24, made by `tools/map_tool.py`) |

#### What it looks like in game

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/zadania.jpg" alt="Mission objectives in Polish"></td>
    <td width="50%"><img src="docs/screenshots/ekwipunek.jpg" alt="Weapon and arrow selection in Polish"></td>
  </tr>
  <tr>
    <td align="center">✅ <em>Objectives and menus</em></td>
    <td align="center">✅ <em>Weapon and arrow names</em></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/ksiazka_list.jpg" alt="A household notice in the game's handwriting font with Polish letters"></td>
    <td><img src="docs/screenshots/ksiazka_kaligrafia.jpg" alt="A Hammerite journal in the game's calligraphy font with Polish letters"></td>
  </tr>
  <tr>
    <td align="center">✅ <em>Letters: the original handwriting, with Polish letters</em></td>
    <td align="center">✅ <em>Books: the original calligraphy, with Polish letters</em></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/napisy_film.jpg" alt="Polish subtitles in the intro cutscene"></td>
    <td><img src="docs/screenshots/mapa.jpg" alt="Bafford's Manor map with Polish lettering"></td>
  </tr>
  <tr>
    <td align="center">✅ <em>Cutscene subtitles</em> (voice stays English)</td>
    <td align="center">✅ <em>Mission maps with Polish lettering</em> (main campaign: maps by raven4444)</td>
  </tr>
  <tr>
    <td colspan="2"><img src="docs/screenshots/mapa_ttm_przed_po.jpg" alt="Detail of the Dayport map: original and Polish"></td>
  </tr>
  <tr>
    <td colspan="2" align="center">✅ <em>Our maps for missions 21–24: original (left) and Polish (right), at full resolution</em></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/mapa_ttm.jpg" alt="The Dayport map with Polish lettering"></td>
    <td><img src="docs/screenshots/ostrzezenie.jpg" alt="The Polish start-up warning screen"></td>
  </tr>
  <tr>
    <td align="center">✅ <em>Dayport (mission 22), the whole map page</em></td>
    <td align="center">✅ <em>Start-up warning screen</em></td>
  </tr>
</table>

<sub>The books, the mission 21–24 maps and the warning screen are generated from the mod's own files by <code>tools/readme_images.py</code> (text, fonts and maps from the installer, backgrounds from the game), so they always show the current version. The other images are in-game screenshots.</sub>

### Requirements

- Thief: The Dark Project Remastered on Steam (Windows, Linux via Proton, or Steam Deck).
- About 650 MB of free space on the game's drive during installation.
- Linux / Steam Deck: `python3` (included in practically every distribution and on the Steam Deck).

### Installing — Windows

1. Download **`Thief-Polski.zip`** from **[Releases](https://github.com/dunjeon/thief-remastered-polski/releases/latest)**.
2. **Close the game.**
3. Extract the zip anywhere.
4. Double-click **`ZAINSTALUJ.bat`** ("install").
   If Windows SmartScreen appears, click **"More info"** → **"Run anyway"**.
5. Start the game. The language switches automatically; otherwise **Options → Language → Polski**.

### Installing — Linux

Close the game, extract the zip, and in a terminal in that folder run:

```bash
bash zainstaluj_linux.sh
```

### Installing — Steam Deck

Switch to **Desktop Mode**, download and extract the zip, open the folder in Dolphin,
right-click → **Open Terminal Here**, run `bash zainstaluj_linux.sh`, then go back to Game Mode.

### Game in a custom folder

The installer searches every Steam library. If it can't find the game it asks for the folder
(the one containing `base.kpf`); on Windows it shows a folder picker. You can also pass it directly:
`bash zainstaluj_linux.sh "/path/to/Thief The Dark Project Remastered"`, or on Windows drag the game folder onto `ZAINSTALUJ.bat`.

### After a game update

A Steam update or **Verify integrity of game files** restores the original files and removes the translation.
Run the installer again. Running it repeatedly is safe; if everything is current it changes nothing.

### Uninstalling

`PRZYWROC.bat` ("restore") on Windows, `bash przywroc_linux.sh` on Linux. This restores the original files and
the previous language. Steam's **Verify integrity of game files** also works, but it leaves the Polish maps in
the game's `res` folder (you can simply delete that folder).

### Troubleshooting

| Problem | Fix |
| --- | --- |
| "Close the game first" | Quit the game fully and run the installer again. |
| "Not enough disk space" | Free about 650 MB on the game's drive. |
| Access denied (Windows) | Right-click `ZAINSTALUJ.bat` → **Run as administrator**. |
| Game still in English | **Options → Language → Polski**. |
| No subtitles in cutscenes or dialogue | In the options enable cutscene subtitles and dialogue subtitles. |
| Antivirus flags the `.bat` | It only runs `patcher/patch.ps1`, a plain-text script you can read. |

### Why does "Polski" replace Portuguese?

The game has a fixed list of nine languages and new ones can't be added, so the translation uses the
Portuguese (Brazil) slot. Portuguese is unavailable while the patch is installed.

<p align="center">
  <img src="docs/screenshots/wybor_jezyka.jpg" alt="The game's language list showing Polski" width="640"><br>
  <em>"Polski" in the language list (Options → Language)</em>
</p>

### What the installer changes

- Replaces the Portuguese text inside `base.kpf` and adds the book fonts with Polish letters (2 fonts, 7 font definitions).
- Replaces the Portuguese start-up warning screen inside `base.kpf` with a Polish one.
- Replaces the Vault descriptions at the end of `t1vault.kpf` (only about 0.5 MB at the end of the file is rewritten;
  the Vault has a single language, so it is Polish whatever language is selected).
- Replaces the 27 `movies/*_pt.srt` subtitle files.
- Copies the Polish mission maps into `res` in the game folder (raven4444's for the main campaign, ours for missions 21–24).
- Sets the game language to Polski.
- **Backs up the originals** to `polski_kopia_zapasowa` in the game folder. Both installers share this folder,
  so either one can undo the other.

The package downloads nothing. The only game-derived files in it are modified ones: the two book fonts with Polish letters added and the mission maps with Polish lettering.

---

## For translators and developers

The full design doc — engine findings, approaches tried, pipeline, installer, risks — is in [docs/DESIGN.md](docs/DESIGN.md).

### Reviewing the translation

[`review/arkusz_recenzji.csv`](review/arkusz_recenzji.csv) is a review sheet with ~190 sample lines from the areas
translated in this project (menus, missions 21–24 books and objectives, voice subtitles by speaker, cutscenes), each with the English
original. Reviewers fill in **Ocena 1-5 / Rating**, **Lepsza wersja / Better version** and **Uwagi / Notes**.

```bash
python3 -I tools/review_sheet.py make                             # regenerate the sheet (new random sample)
python3 -I tools/review_sheet.py apply review/arkusz_recenzji.csv # import the "Better version" column
./build.sh                                                  # rebuild text, subtitles and the installer zip
```

`apply` writes game-text fixes to `translations/review_fixes_pl.txt` (applied last, so it wins; a fix is also
applied to repeated lines with the same English and the same old Polish) and cutscene fixes to `srt_work/done/`.

### Repository layout

| Path | Contents |
| --- | --- |
| `translations/base_pl.txt` | Base Polish language file (original-campaign books, objectives, items, interface). **Not included in this repository**; required for building. |
| `translations/menus_pl.txt` | Remaster menus, options, achievements, hints, speaker names |
| `translations/fixes_pl.txt` | Small corrections to the base text |
| `translations/subs_pl.txt` | All voice subtitles (generated from `subs_work/done/` by `tools/subs_tool.py merge`) |
| `translations/books_pl.txt` | Missions 21–24 books and objectives, other added books |
| `translations/maps_pl.txt` | Polish lettering for the Tarnished Mirror maps: per page, boxes to erase and text to draw (`tools/map_tool.py`) |
| `translations/review_fixes_pl.txt` | Corrections imported from the review sheet (created on first `apply`) |
| `subs_work/done/*.tsv` | Subtitle translations per speaker (`KEY<TAB>Polish`) |
| `srt_work/done/*.tsv` | Cutscene subtitles per video (`cue<TAB>Polish`, ` \| ` = line break) |
| `books_work/done/*.tsv` | Book and objective translations for missions 21–24 |
| `dist/Thief-Polski/` | The installer: `.bat`/`.sh` launchers, `patcher/patch.ps1` (Windows), `patcher/patch.py` (Linux), `dane/books/` font definitions |
| `build.sh`, `build_dist.sh` | Build everything / pack the zip |
| `tools/apply_overrides.py` | Layers override files onto the base file, checks `{}` / `%d` placeholders |
| `tools/subs_tool.py`, `tools/srt_tool.py` | Export/merge work files for subtitles and cutscenes |
| `translations/vault_pl.tsv`, `tools/vault_tool.py` | The Vault (in-game museum) texts and the tool that builds its Polish JSON |
| `tools/warn_tool.py`, `tools/bc7.py` | Polish start-up warning screen (BC7 texture) |
| `tools/check_subs.py`, `tools/review_sheet.py` | Quality checks, review sheet |
| `tools/font_tool.py`, `tools/map_tool.py` | Polish book fonts; Polish Tarnished Mirror maps (both built from your own game files) |
| `tools/readme_images.py` | Regenerates the README pictures of books, maps and the warning screen from the build output |

### Building

Requires the game installed (with the *Tarnished Mirror* HD maps, `mods/ttm_hd.kpf`, for the map step), `python3` with
`numpy`, `Pillow` and `fontTools` (installed system-wide or in a virtual environment: the tools run with `python3 -I`,
which ignores `pip install --user`), `7z`, `curl`, and the base language file `translations/base_pl.txt`, which is not
distributed here. The English text, cutscene timings, Vault, fonts and maps are read from **your own game install**;
no game files are stored in this repository. `build_dist.sh` downloads raven4444's map release once (checked by SHA-256).

```bash
./build.sh                                   # default Steam path
THIEF_DIR="/path/to/game" ./build.sh         # elsewhere
```

Output in `patch/`: `localization/loc_portuguese.txt`, `movies/*_pt.srt`, `vault/*.json`, `gfx/warn_brazport_*.dds`,
`fonts/` (2 fonts) and `res/` (Tarnished Mirror maps); then `dist/Thief-Polski.zip`. The map step alone takes about
6 minutes.

### How it works

- The engine's language list is hardcoded (english, french, italian, german, spanish, brazport, japanese,
  chinese_hans, chinese_hant), so Polish uses the `pt` slot, renamed **Polski** (`weight = "600"`).
- Text must live inside `base.kpf`: `mods/` and loose files are mounted after localization is loaded.
- Book fonts: `books/<style>/pt/TEXTFONT.FON` (VFONT text) point at `fonts/jd-polski.ttf` and
  `fonts/Delphin-Two-polski.otf`, the game's English book fonts with Polish letters added by `tools/font_tool.py`
  from marks each font already has. The build reads the fonts from your game; the repository holds no font files.
- Tarnished Mirror maps (missions 21–24): `tools/map_tool.py` takes the game's HD maps (`mods/ttm_hd.kpf`), removes the
  English lettering, writes the Polish from `translations/maps_pl.txt` in matching game fonts (Caveat, and the two
  Polish book fonts) and saves DXT1 files with the original names, which the installer puts in `<game>/res`.
  Every label is one line of the spec (box to erase, font, size, position, angle, text), so others can fix or reuse it.
- Cutscene subtitles are loose `movies/<name>_pt.srt` files (UTF-8 with BOM, CRLF); timings come from the
  English file, or the French one where no English file exists.
- Selected language: `seta g_language "pt"` in `kexengine.cfg` (`Saved Games/Nightdive Studios/Thief Remastered`).

### Translation conventions

- Speaker gender sets verb forms. Female: servant SV2, Christine (OP2), the Duchess, the Fishwoman, Viktoria;
  cultist CL2 is gender-neutral.
- Hammerites speak archaic Polish; ape-men and the Trickster speak broken or twisted Polish.
- Constantine addresses Garrett formally (*panie Garrett*).
- Vocative of Garrett: *Garretcie*.
- Polish quotation marks „…”; inside loc files only `"` and newlines are escaped (`\"`, `\n`).
- `tools/check_subs.py` checks gender forms, leftover English, punctuation and glossary terms.

| English | Polish |
| --- | --- |
| Hammerites | Młotodzierżcy / Młoty |
| Keepers | Strażnicy |
| Trickster | Szachraj |
| Cutty | Kusy |
| burrick | bełkotliwiec |
| Constantine / Felix | Konstantyn / Feliks |
| Viktoria | Wiktoria |
| Guildmaster | Mistrz Gildii |
| City Wardens | Zarządcy Miasta |
| Lost City / Precursors | Zaginione Miasto / Prekursorzy |
| Downwinders | Zawietrznicy |
| Hand Brotherhood | Bractwo Dłoni |
| Overlord's Fancy | Kaprys Suwerena |
| Cragscleft | Rozpadliny |
| Dayport | Dzienny Port |
| Shalebridge | Przedmoście |
| Taffer (insult) | łacher |
| The Tarnished Mirror | Zmatowiałe Zwierciadło |
| Guard (speaker label) | WARTOWNIK |

### License and disclaimer

The tools, installers and translations made in this project are released under the [MIT License](LICENSE).
The license does not cover the game or its original text.

The Polish mission maps come from raven4444's [thief-tdp-remastered-pl](https://github.com/raven4444/thief-tdp-remastered-pl) (MIT License). Thank you!
The maps of missions 21–24 are our own (`tools/map_tool.py`, `translations/maps_pl.txt`); feel free to build on them, as we built on others' work.

Fan project, not affiliated with Nightdive Studios, Square Enix or Eidos. You need a legitimate copy of the game.
All trademarks belong to their owners.
