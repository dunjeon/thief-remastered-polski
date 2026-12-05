# Thief Remastered — Polish Translation: Design Doc

Author: Dunjeon · Last updated: 2026-12-04

## Overview

Thief: The Dark Project Remastered runs fully in Polish text, installed by a one-click patcher for Windows and Linux. Voices stay English.

| Area | State |
| --- | --- |
| Menus, options, achievements, hints | Done, confirmed in-game |
| Voice subtitles (4,253 lines) | Done, quality-checked |
| Books, scrolls, objectives, item names | Done, including missions 21–24 |
| Cutscene and briefing subtitles (27 files, 397 cues) | Done |
| Polish letters in book fonts | Done, in-game check pending |
| Installer (Windows + Linux) | Done, sandbox-tested; real Windows run pending |

In the game the language appears as **Polski**, in the slot that normally holds Portuguese (Brazil).

## What we know about the engine

The KEX engine supports a fixed list of nine languages, so a new language can only replace an existing slot.

| Topic | Finding |
| --- | --- |
| Language list | Hardcoded in the exe: english, french, italian, german, spanish, brazport, japanese, chinese_hans, chinese_hant. Extra `loc_*.txt` files are ignored. |
| Text files | `base.kpf` (a zip, 613 entries, ~596 MB, mostly stored) holds `localization/loc_<lang>.txt`, one per language, with a `[!meta]` header (id, name, weight). |
| Mount order | `base`, `thief`, `thiefee`, `t1vault` kpf mount at ~0.02 s and localization is read then; `mods/` mount ~6 s later, too late to change text. Loose files in the game folder are also ignored. |
| Selected language | `seta g_language "pt"` in `kexengine.cfg` (`Saved Games\Nightdive Studios\Thief Remastered`). Voice language is a separate setting. |
| Book fonts | `books/<style>/<lang>/TEXTFONT.FON` are small VFONT text files pointing at `EBGaramond-Bold.ttf`, which has Polish letters. Without a `pt` font folder, books fall back to a font without them. |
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
| Start-up photosensitivity warning | 1 screen | `warn_tool.py` |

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
| Guard (speaker label) | WARTOWNIK |

## Build pipeline

`./build.sh` turns the translation sources into one text file, 27 subtitle files and the installer zip in one step. It reads the English text and cutscene timings from the user's own game, so the repository holds no game files.

1. Extract the English reference text from the game's `base.kpf` (first run only).
2. Start from `translations/base_pl.txt`, set id `pt` and weight `600`.
3. `apply_overrides.py` layers `menus_pl.txt`, `fixes_pl.txt`, `subs_pl.txt`, `books_pl.txt` and, if present, `review_fixes_pl.txt`, in that order. It checks that `{}` and `%d` placeholders match the English. Output: `patch/localization/loc_portuguese.txt` (5,218 overrides).
4. `srt_tool.py build` turns `srt_work/done/*.tsv` into `patch/movies/*_pt.srt`, using the source cue timings. It fails if any cue is missing.
   Briefing videos open with a Keeper quote drawn into the picture; the English `.srt` has no cue for it, but the other
   official languages do. These cues are found as French cues that overlap no English cue (`frN` keys in the TSVs), and
   `@start --> end` keys add cues that exist in no language (the *Tarnished Mirror* title card).
5. `vault_tool.py build` writes `patch/vault/*.json`: the game's English Vault JSON with titles and descriptions
   from `translations/vault_pl.tsv`, keyed by a SHA-1 of the English text so the repository holds no English game text
   (`vault_tool.py export … <out.tsv> translations/vault_pl.tsv` lists key, English and Polish side by side). If the
   game is already patched, the English JSON is read from the installer's backup. Numbers are `#` placeholders, so one entry covers "Chapter 1…12"; quoted
   unused-voice lines are taken from the Polish voice subtitles by sound file name.
6. `warn_tool.py` builds `patch/gfx/warn_brazport_{720,2160}.dds`: the background is the per-pixel minimum of the nine
   official warning screens (which removes their text), the Polish text is set in the game's MarcellusSC font, and
   `bc7.py` encodes it as BC7 with the original header and mip chain.
7. `build_dist.sh` copies everything into the installer's `dane/` folder and packs `dist/Thief-Polski.zip`.

The game folder defaults to the Steam path; `THIEF_DIR` overrides it.

| Tool | Job |
| --- | --- |
| `subs_tool.py` | Export subtitles per speaker to work files, merge translations back to every matching key |
| `srt_tool.py` | Export cutscene cues to work files, build `.srt` files |
| `vault_tool.py` | Export untranslated Vault strings, build the Polish Vault JSON |
| `warn_tool.py`, `bc7.py` | Build the Polish warning screen as BC7 DDS |
| `check_subs.py` | Automated subtitle checks |
| `review_sheet.py` | Make the reviewer sheet, import reviewers' corrections |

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
3. Write the Polish text, 7 book fonts and the Polish warning screen into `base.kpf` (replacing `warn_brazport_*`;
   the Portuguese originals are backed up separately, so upgrading from an older patch version also backs them up).
4. Copy the 27 subtitle files.
5. Translate the Vault: its JSON entries are the last ones in the ~2 GB `t1vault.kpf`, so the installer backs up the
   original bytes from the first JSON entry to the end (~0.5 MB, `skarbiec_koniec.bin` + offset/size in
   `skarbiec_koniec.txt`) and rewrites only that tail and the central directory in place. If `defs.json` is neither the
   original English nor ours, another mod changed the Vault and it is left alone.
6. Set the language to Polski.

Running it again changes nothing. All messages are shown in Polish with an English line under each.

**Restore:** put back the original text and warning screen, remove the added fonts, write the original tail back into `t1vault.kpf` (byte-identical), restore the subtitles and the previous language, then delete the backup folder.

**Testing:** in a sandbox copy, install, repeat install, restore to a byte-identical archive, and cross-restores both ways all passed. The Windows script was run under PowerShell 7 on Linux; it has not yet run on a real Windows PC. The Vault and warning-screen changes were tested with the Linux installer (install, repeat, upgrade from the previous version, restore: `t1vault.kpf` byte-identical, `base.kpf` same entries and contents); the Windows Vault code (C# compiled by `Add-Type`) was compiled with the .NET SDK at C# 5 and writes the same bytes as the Python installer, but the PowerShell script as a whole has not been rerun.

## Quality checks and review

Automated checks pass; the remaining subtitle flags were reviewed and are false positives or deliberate.

- `check_subs.py` checks every subtitle for missing lines, leftover English, length, punctuation and quote balance, line-break count, stray Cyrillic, speaker-gender verb forms and glossary consistency.
- The build rejects mismatched placeholders and missing cutscene cues.

**Human review** runs through `review/arkusz_recenzji.csv`, a 189-line sample from the areas translated in this project, with the English original beside each line.

| Area | Lines |
| --- | --- |
| Voice subtitles, by speaker | 100 |
| Cutscenes and briefings | 44 |
| Menus and options | 25 |
| Missions 21–24 and other books | 20 |

Reviewers fill in a 1–5 rating, a better version and notes. `review_sheet.py apply` imports the better versions: text fixes go to `translations/review_fixes_pl.txt`, which is applied last, and cutscene fixes go into `srt_work/done/`. A fix also reaches repeated lines with the same English and the same old Polish.

## Limits, risks and open items

The main open risk is an untested run on real Windows.

**Known limits**

- Portuguese is unavailable while the patch is installed.
- Voices stay English.
- Text drawn into the videos (place names on the briefing maps, credits) stays English in every official language; translating it would mean re-encoding the videos.
- The Vault has one language, so with the patch installed it is Polish whatever language is selected.
- Every Steam update or file verification removes the patch; the user reruns the installer.
- The base language file `translations/base_pl.txt` is not included in this repository, so building the installer requires obtaining it separately.

**Risks**

| Risk | Mitigation |
| --- | --- |
| A game update changes `base.kpf` layout or text keys | Rebuild with `./build.sh`; placeholder checks catch changed strings |
| Windows PowerShell 5.1 behaves differently from PowerShell 7 | First real Windows run by a tester |
| Program Files permissions block writing | README tells users to run as administrator |

**Open items**

- [ ] In-game check of Polish letters in books and scrolls
- [ ] In-game check of cutscene subtitles (letters, line length), including the briefing quotes
- [ ] In-game check of the Vault (Polish letters in its font, text length) and of the warning screen
- [ ] First install on a real Windows PC
- [ ] Collect the review sheet from Polish reviewers and import fixes

## Repository

The project is released under the MIT License; [NOTICE](../NOTICE) states that the game and its original text are not covered. The repository holds the tools, installers, translation sources and the review sheet. Game files, backups and build output are excluded by `.gitignore`.
