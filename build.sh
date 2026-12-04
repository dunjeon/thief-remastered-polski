#!/bin/bash
# Build the Polish translation from the sources in translations/ and srt_work/done/,
# then pack the installer (dist/Thief-Polski.zip).
#
#   ./build.sh                 # game in the default Steam folder
#   THIEF_DIR=/path ./build.sh # game elsewhere
#
# Needs: python3, 7z, and an unmodified copy of the game's English text + cutscene subtitles
# (read from your own game install; nothing from the game is stored in this repository).
set -e
cd "$(dirname "$0")"
G="${THIEF_DIR:-$HOME/.local/share/Steam/steamapps/common/Thief The Dark Project Remastered}"
[ -f "$G/base.kpf" ] || { echo "Game not found: $G  (set THIEF_DIR)"; exit 1; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT

# 1. English reference text (from the game; English is never modified by the patch)
if [ ! -f subs_work/loc_english_ref.txt ]; then
  unzip -p "$G/base.kpf" localization/loc_english.txt > subs_work/loc_english_ref.txt
  echo "Extracted English reference text from the game."
fi

# 2. Game text -> patch/localization/loc_portuguese.txt (Polish in the Portuguese slot)
mkdir -p patch/localization
sed -e 's/^id = "pl"/id = "pt"/' -e 's/^weight = "1000"/weight = "600"/' translations/base_pl.txt > "$T/base_pt.txt"
OVR=(translations/menus_pl.txt translations/fixes_pl.txt translations/subs_pl.txt translations/books_pl.txt)
[ -f translations/review_fixes_pl.txt ] && OVR+=(translations/review_fixes_pl.txt)
python3 -I apply_overrides.py "$T/base_pt.txt" "${OVR[@]}" patch/localization/loc_portuguese.txt

# 3. Cutscene subtitles (work files with the English cues are regenerated if missing)
[ -d srt_work/todo ] || python3 -I srt_tool.py export "$G/movies" srt_work >/dev/null
#    -> patch/movies/*_pt.srt (timings from the game's English/French files)
python3 -I srt_tool.py build "$G/movies" srt_work patch/movies | grep -v ' cues -> ' || true

# 4. Installer package
bash build_dist.sh
