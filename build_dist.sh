#!/bin/bash
# Refresh dist/Thief-Polski/dane from patch/ and pack dist/Thief-Polski.zip for sharing.
set -e
cd "$(dirname "$0")"
D=dist/Thief-Polski/dane
rm -rf "$D/localization" "$D/movies" "$D/res"
mkdir -p "$D/localization" "$D/movies/thief-ttm"
cp patch/localization/loc_portuguese.txt "$D/localization/"
cp patch/movies/*_pt.srt "$D/movies/"
cp patch/movies/thief-ttm/*_pt.srt "$D/movies/thief-ttm/"
rm -rf "$D/vault" "$D/gfx"
cp -r patch/vault "$D/vault"                                     # Polish Vault text (t1vault.kpf)
mkdir -p "$D/gfx" && cp patch/gfx/warn_brazport_*.dds "$D/gfx/"   # Polish warning screen
rm -rf "$D/fonts" && mkdir -p "$D/fonts" && cp patch/fonts/* "$D/fonts/"   # Polish book fonts

# Polish-lettered mission maps by raven4444 (MIT, github.com/raven4444/thief-tdp-remastered-pl).
# Pinned to their v1.1 release; the installers copy them to <game>/res, which the game
# reads before its HD map pack.
MAPS_URL=https://github.com/raven4444/thief-tdp-remastered-pl/releases/download/v1.1/thief-tdp-remastered-pl.zip
MAPS_SHA=64b912705e6b0c399d8c71efd105a9a193cb58c5e4902e7783bfa686bfb1c5a9
MAPS_ZIP=cache/raven4444-v1.1.zip
mkdir -p cache
if ! echo "$MAPS_SHA  $MAPS_ZIP" | sha256sum -c --status 2>/dev/null; then
    echo "Downloading maps (raven4444 v1.1)..."
    curl -fL --retry 3 -o "$MAPS_ZIP" "$MAPS_URL"
    echo "$MAPS_SHA  $MAPS_ZIP" | sha256sum -c --status || { echo "Map download checksum mismatch" >&2; exit 1; }
fi
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
unzip -q "$MAPS_ZIP" mods/thief_pl_mod.kpf -d "$T"
mkdir -p "$D/res"
unzip -q "$T/mods/thief_pl_mod.kpf" 'intrface/*' -d "$D/res"
# Our own Polish Tarnished Mirror maps (missions 21-24, made by tools/map_tool.py in build.sh)
[ -d patch/res ] && cp -r patch/res/. "$D/res/"
echo "maps: $(find "$D/res" -type f | wc -l) files"

rm -f dist/Thief-Polski.zip
find dist/Thief-Polski -name __pycache__ -prune -exec rm -rf {} +   # left by test runs of patch.py
(cd dist && 7z a -tzip -mcu=on Thief-Polski.zip Thief-Polski '-xr!__pycache__' '-xr!*.pyc' >/dev/null)
echo "dist/Thief-Polski.zip: $(du -h dist/Thief-Polski.zip | cut -f1)"
