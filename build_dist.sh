#!/bin/bash
# Refresh dist/Thief-Polski/dane from patch/ and pack dist/Thief-Polski.zip for sharing.
set -e
cd "$(dirname "$0")"
D=dist/Thief-Polski/dane
rm -rf "$D/localization" "$D/movies"
mkdir -p "$D/localization" "$D/movies/thief-ttm"
cp patch/localization/loc_portuguese.txt "$D/localization/"
cp patch/movies/*_pt.srt "$D/movies/"
cp patch/movies/thief-ttm/*_pt.srt "$D/movies/thief-ttm/"
rm -f dist/Thief-Polski.zip
(cd dist && 7z a -tzip -mcu=on Thief-Polski.zip Thief-Polski >/dev/null)
echo "dist/Thief-Polski.zip: $(du -h dist/Thief-Polski.zip | cut -f1)"
