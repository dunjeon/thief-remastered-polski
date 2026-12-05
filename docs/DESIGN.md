# Thief Remastered — Polish Translation: Design Doc

Author: Dunjeon · Last updated: 2026-12-05 (release v1.1)

## Overview

Thief: The Dark Project Remastered runs fully in Polish text, installed by a one-click patcher for Windows and Linux. Voices stay English.

| Area | State |
| --- | --- |
| Menus, options, achievements, hints | Done, confirmed in-game |
| Voice subtitles (4,253 lines) | Done, quality-checked |
| Books, scrolls, objectives, item names | Done, including missions 21–24 |
| Cutscene and briefing subtitles (27 files, 397 cues) | Done |
| Polish letters in book fonts | Done: the English book fonts with Polish letters added; in-game check pending |
| Mission maps | Original campaign: raven4444's Polish maps, confirmed in-game. *Tarnished Mirror* (missions 21–24): our own, in-game check pending |
| Installer (Windows + Linux) | Done, sandbox-tested; real Windows run pending. Published as GitHub releases (v1.1: ~325 MB zip) |

In the game the language appears as **Polski**, in the slot that normally holds Portuguese (Brazil).

## What we know about the engine

The KEX engine supports a fixed list of nine languages, so a new language can only replace an existing slot.

| Topic | Finding |
| --- | --- |
| Language list | Hardcoded in the exe: english, french, italian, german, spanish, brazport, japanese, chinese_hans, chinese_hant. Extra `loc_*.txt` files are ignored. |
| Text files | `base.kpf` (a zip, 613 entries, ~596 MB, mostly stored) holds `localization/loc_<lang>.txt`, one per language, with a `[!meta]` header (id, name, weight). |
| Mount order | `base`, `thief`, `thiefee`, `t1vault` kpf mount at ~0.02 s and localization is read then; `mods/` mount ~6 s later, too late to change text. Loose files in the game folder are also ignored for text. |
| Mission maps | `intrface/missNN/english/PAGEnnn.dds` (pages) and `PnnnRxxx.dds` (region overlays: full copies of a page with one area highlighted). The HD packs in `mods/` hold 2208×1440 DXT1 maps. Loose files in `<game>/res` are read first (the engine's `uber_mod_path`), so Polish maps placed there replace the HD ones without the Mods menu. |
| Selected language | `seta g_language "pt"` in `kexengine.cfg` (`Saved Games\Nightdive Studios\Thief Remastered`). Voice language is a separate setting. |
| Book fonts | `books/<style>/<lang>/TEXTFONT.FON` are small VFONT text files naming a font in `base.kpf` `fonts/` and its size. English uses `j.d.ttf` (handwriting: `ledger`, `parch`, `parch2`, `pbook2`) and `Delphin-Two.otf` (calligraphy: `ledger2`, `parch3`, `PBOOK`); neither has Polish letters, so official German uses FuzzyBubbles and Spanish Quintessential instead. Without a `pt` font folder, books fall back to a font without Polish letters. This project adds the Polish letters to the two English fonts (`tools/font_tool.py`). |
| Cutscene subtitles | Loose `movies/<name>_<lang>.srt` files (UTF-8 with BOM, CRLF), read at playback, so they can be replaced directly. English files have no suffix; the intro and mission-complete clips exist only in other languages. |
| Menu names | The options menu is **Ustawienia**; subtitles have separate switches for cutscenes and dialogue. |

## Approaches tried

Only patching `base.kpf` itself works; every non-invasive route failed.

| Approach | Result | Why |
| --- | --- | --- |
| A: new `pl` language via a mod | Failed | Language list is hardcoded |
| B: overwrite English via a mod | Not pursued | Mods mount after text is loaded |
| C: Polish in the Portuguese slot via a mod | Failed | Same mount-order problem |
| Loose files in the game folder | Failed | Engine reads text only from archives |
| Patch `base.kpf`, Portuguese slot, named "Polski" | **Works** | Confirmed in-game |

The final design keeps the language id `pt` but renames it to Polski with weight 600, so it sorts sensibly in the menu. Book fonts and cutscene subtitles use the same `pt` slot, so one language switch turns on everything.

## Translation content

About 57,000 words of game text are Polish; roughly 40,000 of them were translated in this project.

| Area | Size | Source file |
| --- | --- | --- |
| Base text: original-campaign books, objectives, items, interface | ~17,400 words | `translations/base_pl.txt` (not included) + `fixes_pl.txt` |
| Voice subtitles | 4,253 lines, ~28,500 words | `translations/subs_pl.txt` |
| Tarnished Mirror (missions 21–24) books and goals, other added books | ~7,600 words | `translations/books_pl.txt` |
| Remaster menus, options, achievements, hints | 790 entries, ~2,400 words | `translations/menus_pl.txt` |
| Cutscenes and briefings | 27 files, 499 cues | `srt_work/done/*.tsv` |
| The Vault (in-game museum) | 1,197 strings | `translations/vault_pl.tsv` |
| Start-up photosensitivity warning | 1 screen | `tools/warn_tool.py` |
| *Tarnished Mirror* map lettering | 17 pages, 86 labels | `translations/maps_pl.txt` |

**Conventions**

- Speaker gender drives verb forms. Female: servant SV2, Christine (OP2), the Duchess, the Fishwoman, Viktoria. Cultist CL2 stays gender-neutral.
- Hammerites speak archaic Polish; ape-men and the Trickster speak broken or twisted Polish.
- Constantine addresses Garrett formally ("panie Garrett").
- Polish quotes are „…” and are never escaped.

**Glossary**

| English | Polish |
| --- | --- |
| Hammerites | Młotodzierżcy / Młoty |
| Keepers | Strażnicy |
| Trickster | Szachraj |
| Cutty | Kusy |
| burrick | bełkotliwiec |
| Constantine / Felix | Konstantyn / Feliks |
| Guildmaster | Mistrz Gildii |
| City Wardens | Zarządcy Miasta |
| Lost City / Precursors | Zaginione Miasto / Prekursorzy |
| Downwinders | Zawietrznicy |
| Hand Brotherhood | Bractwo Dłoni |
| Overlord's Fancy | Kaprys Suwerena |
| Cragscleft | Rozpadliny |
| The Tarnished Mirror | Zmatowiałe Zwierciadło |
| Dayport / Shalebridge | Dzienny Port / Przedmoście |
| Customs House | Urząd Celny |
| Thyellas Castle | Zamek Thyellasów |
| The Drowned Fisherman | Pod Utopionym Rybakiem |
| Guest Tower | Wieża Gościnna |
| He Who Beholds | Ten, Który Spogląda |
| Guard (speaker label) | WARTOWNIK |

## Build pipeline

`./build.sh` turns the translation sources into one text file, 27 subtitle files, the Vault text, the warning screen, two fonts, the *Tarnished Mirror* maps and the installer zip in one step. It reads the English text, cutscene timings, fonts and maps from the user's own game, so the repository holds no game files.

1. Extract the English reference text from the game's `base.kpf` (first run only).
2. Start from `translations/base_pl.txt`, set id `pt` and weight `600`.
3. `tools/apply_overrides.py` layers `menus_pl.txt`, `fixes_pl.txt`, `subs_pl.txt`, `books_pl.txt` and, if present, `review_fixes_pl.txt`, in that order. It checks that `{}` and `%d` placeholders match the English. Output: `patch/localization/loc_portuguese.txt` (5,218 overrides).
4. `tools/srt_tool.py build` turns `srt_work/done/*.tsv` into `patch/movies/*_pt.srt`, using the source cue timings. It fails if any cue is missing.
   Briefing videos open with a Keeper quote drawn into the picture; the English `.srt` has no cue for it, but the other
   official languages do. These cues are found as French cues that overlap no English cue (`frN` keys in the TSVs), and
   `@start --> end` keys add cues that exist in no language (the *Tarnished Mirror* title card).
5. `tools/vault_tool.py build` writes `patch/vault/*.json`: the game's English Vault JSON with titles and descriptions
   from `translations/vault_pl.tsv`, keyed by a SHA-1 of the English text so the repository holds no English game text
   (`tools/vault_tool.py export … <out.tsv> translations/vault_pl.tsv` lists key, English and Polish side by side). If the
   game is already patched, the English JSON is read from the installer's backup. Numbers are `#` placeholders, so one entry covers "Chapter 1…12"; quoted
   unused-voice lines are taken from the Polish voice subtitles by sound file name.
6. `tools/warn_tool.py` builds `patch/gfx/warn_brazport_{720,2160}.dds`: the background is the per-pixel minimum of the nine
   official warning screens (which removes their text), the Polish text is set in the game's MarcellusSC font, and
   `tools/bc7.py` encodes it as BC7 with the original header and mip chain.
7. `tools/font_tool.py` makes `patch/fonts/jd-polski.ttf` and `patch/fonts/Delphin-Two-polski.otf`: the game's two English book
   fonts with the 18 missing Polish letters added. Each letter is built from marks the font already has, so it matches
   the pen: the acute of ó/Ó (ć ń ś ź), the dot of i (ż), the cedilla of ç turned 180° (Delphin) or the comma mirrored
   (j.d) as the ogonek (ą ę), and the hyphen shortened and tilted as the stroke (ł). The fonts are read from the
   player's `base.kpf`, so the repository holds no font files; the installer zip does. The 7 `pt` `TEXTFONT.FON` files
   use them at the English sizes (17 and 23); Polish text in them is no wider than with the earlier substitutes.
8. `tools/map_tool.py build` makes `patch/res/intrface/miss2N/english/*.dds`: Polish lettering for the *Tarnished Mirror*
   maps (missions 21–24, 17 pages and their 86 region overlays, read from the game's `mods/ttm_hd.kpf`). Per page,
   `translations/maps_pl.txt` lists boxes to erase and Polish text to draw. Erasing finds ink (darker or redder than the
   local paper) inside the box, keeps shapes that cross the box edge (walls, arrows) unless the entry says `all`, and
   fills from the surrounding paper plus grain from a clean nearby patch. Lettering uses the fonts that match each
   hand: Caveat Bold, slanted and thickened (missions 21–22 marker), Delphin-Two-polski (mission 23 book hand and
   titles), jd-polski (mission 24 and the mission 22 overview). Every overlay of a page gets the same changes, so the
   highlights stay. Output is DXT1 with the original header, names and 12 mips; the installers copy it to `<game>/res`
   like the other maps. Place names follow the translation (Dzienny Port, Urząd Celny, Mistrz Gildii, Zamek
   Thyellasów, Pod Utopionym Rybakiem, Wieża Gościnna, Ten, Który Spogląda). `tools/map_tool.py preview` and `grid` help
   check a page and read coordinates. A full build takes about 6 minutes.
9. `build_dist.sh` copies everything into the installer's `dane/` folder, adds raven4444's Polish maps for the original
   campaign (their v1.1 release, downloaded once into `cache/` and checked against a pinned SHA-256) and packs
   `dist/Thief-Polski.zip`. Maps are about 95% of the zip.

The game folder defaults to the Steam path; `THIEF_DIR` overrides it.

| Tool | Job |
| --- | --- |
| `tools/subs_tool.py` | Export subtitles per speaker to work files, merge translations back to every matching key |
| `tools/srt_tool.py` | Export cutscene cues to work files, build `.srt` files |
| `tools/vault_tool.py` | Export untranslated Vault strings, build the Polish Vault JSON |
| `tools/warn_tool.py`, `tools/bc7.py` | Build the Polish warning screen as BC7 DDS |
| `tools/font_tool.py` | Add Polish letters to the game's two English book fonts |
| `tools/map_tool.py` | Reletter the Tarnished Mirror maps from `translations/maps_pl.txt` (`build`, `preview`, `grid`) |
| `tools/readme_images.py` | Render the README pictures (books in the Polish fonts on the game's HD pages, map before/after, warning screen) from the build output into `docs/screenshots/` |
| `tools/check_subs.py` | Automated subtitle checks |
| `tools/review_sheet.py` | Make the reviewer sheet, import reviewers' corrections |

## Installer

Two installers with identical behaviour share one backup folder, so either can undo the other.

| | Windows | Linux / Steam Deck |
| --- | --- | --- |
| Launch | `ZAINSTALUJ.bat` / `PRZYWROC.bat` | `zainstaluj_linux.sh` / `przywroc_linux.sh` |
| Engine | PowerShell + .NET ZipArchive (update in place) | Python 3 zipfile (rewrite to temp, then swap) |
| Finding the game | Steam registry + library folders, then a folder picker | Steam, Flatpak and Snap library folders, then a prompt |
| Config file | `Saved Games` folder | Proton prefix under `compatdata/4200960` |

**Install:**

1. Refuse if the game is running or there is less than ~650 MB free.
2. Back up the original Portuguese text, subtitles and config into `<game>/polski_kopia_zapasowa`. This happens only while the archive is still unpatched, so the backup always holds true originals.
3. Write the Polish text, the 7 book-font definitions, the 2 Polish book fonts (`fonts/jd-polski.ttf`,
   `fonts/Delphin-Two-polski.otf`) and the Polish warning screen into `base.kpf` (replacing `warn_brazport_*`;
   the Portuguese originals are backed up separately, so upgrading from an older patch version also backs them up).
4. Copy the 27 subtitle files.
5. Copy the Polish mission maps (raven4444's for the original campaign, ours for missions 21–24) into `<game>/res`.
   New files are listed in `mapy_dodane.txt`; an existing file that is not ours is backed up first.
6. Translate the Vault: its JSON entries are the last ones in the ~2 GB `t1vault.kpf`, so the installer backs up the
   original bytes from the first JSON entry to the end (~0.5 MB, `skarbiec_koniec.bin` + offset/size in
   `skarbiec_koniec.txt`) and rewrites only that tail and the central directory in place. If `defs.json` is neither the
   original English nor ours, another mod changed the Vault and it is left alone.
7. Set the language to Polski.

Files the patch adds to `base.kpf` are listed in `fonty_dodane.txt` in the backup folder. Upgrading an earlier install adds
any newly added files to that list, so restoring removes them too. Running it again changes nothing. All messages are shown in Polish with an English line under each.

**Restore:** put back the original text and warning screen, remove the added fonts, write the original tail back into `t1vault.kpf` (byte-identical), restore the subtitles, remove the maps listed in `mapy_dodane.txt` (putting back any backed-up file and removing empty folders), restore the previous language, then delete the backup folder.

**Testing:** in a sandbox copy, install, repeat install, restore to a byte-identical archive, and cross-restores both ways all passed. The Windows script was run under PowerShell 7 on Linux; it has not yet run on a real Windows PC. The Vault and warning-screen changes were tested with the Linux installer (install, repeat, upgrade from the previous version, restore: `t1vault.kpf` byte-identical, `base.kpf` same entries and contents); the Windows Vault code (C# compiled by `Add-Type`) was compiled with the .NET SDK at C# 5 and writes the same bytes as the Python installer, but the PowerShell script as a whole has not been rerun.


**Testing (2026-12-05, Tarnished Mirror maps):** the Linux installer on a copy of the game with the previous version installed added the 103 map files, a repeat install changed nothing, and restore removed them all. Overlays were checked against the originals: highlights unchanged apart from the lettering. Not yet checked in game: that `<game>/res` takes priority over `mods/ttm_hd.kpf` for missions 21–24 (it does for the main campaign's maps).

**Testing (2026-12-05, book fonts):** the book-font upgrade was tested with both scripts on a copy of an installed game: upgrade from the
previous version, repeat install (no change), restore (all 613 `base.kpf` entries identical to the original, the two
fonts removed). PowerShell 7 needed extra assembly references for the Vault code (`System.Collections`, `System.Runtime`,
`System.IO.Compression.ZipFile`); they are added only under PowerShell 7, so Windows PowerShell 5.1 runs the code unchanged. A later review found the j.d font's `hdmx` table (per-size widths) still sized for the old glyph count, which gave ł a zero width at small sizes in renderers that use it; `tools/font_tool.py` now drops `hdmx`/`LTSH`/`VDMX` and updates the OS/2 Unicode ranges.

## Quality checks and review

Automated checks pass; the remaining subtitle flags were reviewed and are false positives or deliberate.

- `tools/check_subs.py` checks every subtitle for missing lines, leftover English, length, punctuation and quote balance, line-break count, stray Cyrillic, speaker-gender verb forms and glossary consistency.
- The build rejects mismatched placeholders and missing cutscene cues.

**Human review** runs through `review/arkusz_recenzji.csv`, a 189-line sample from the areas translated in this project, with the English original beside each line.

| Area | Lines |
| --- | --- |
| Voice subtitles, by speaker | 100 |
| Cutscenes and briefings | 44 |
| Menus and options | 25 |
| Missions 21–24 and other books | 20 |

Reviewers fill in a 1–5 rating, a better version and notes. `tools/review_sheet.py apply` imports the better versions: text fixes go to `translations/review_fixes_pl.txt`, which is applied last, and cutscene fixes go into `srt_work/done/`. A fix also reaches repeated lines with the same English and the same old Polish.

## Limits, risks and open items

The main open risk is an untested run on real Windows.

**Known limits**

- Portuguese is unavailable while the patch is installed.
- Voices stay English.
- Text drawn into the videos (place names on the briefing maps, credits) stays English in every official language; translating it would mean re-encoding the videos.
- The Vault has one language, so with the patch installed it is Polish whatever language is selected.
- Every Steam update or file verification removes the patch; the user reruns the installer. Verification leaves the
  maps in `<game>/res`; the uninstaller removes them.
- The download is large (~325 MB) because it carries the mission maps as finished images.
- A DLL loader (as in raven4444's project) was considered on 2026-12-04 and again on 2026-12-05 and not adopted: it
  would survive game updates and could add a real language entry, but needs a launch option under Proton/Steam Deck,
  draws antivirus warnings and must follow every game patch.
- The base language file `translations/base_pl.txt` is not included in this repository, so building the installer requires obtaining it separately.

**Risks**

| Risk | Mitigation |
| --- | --- |
| A game update changes `base.kpf` layout or text keys | Rebuild with `./build.sh`; placeholder checks catch changed strings |
| Windows PowerShell 5.1 behaves differently from PowerShell 7 | First real Windows run by a tester |
| Program Files permissions block writing | README tells users to run as administrator |

**Open items**

- [ ] In-game check of Polish letters in books and scrolls (now in the English book fonts)
- [ ] In-game check of the *Tarnished Mirror* maps (missions 21–24): that `<game>/res` overrides `mods/ttm_hd.kpf` there
- [ ] In-game check of cutscene subtitles (letters, line length), including the briefing quotes
- [ ] In-game check of the Vault (Polish letters in its font, text length) and of the warning screen
- [ ] First install on a real Windows PC
- [ ] Collect the review sheet from Polish reviewers and import fixes

## Repository

The project is released under the MIT License; [NOTICE](../NOTICE) states that the game and its original text are not covered, nor the fonts and maps derived from game files. The repository holds the tools, installers, translation sources and the review sheet. Game files, backups and build output (including the generated fonts and maps) are excluded by `.gitignore`.

**Releases:** v1.0 (2026-12-04) and v1.1 (2026-12-05: book fonts, *Tarnished Mirror* maps, installer fixes), each with `Thief-Polski.zip` attached.
