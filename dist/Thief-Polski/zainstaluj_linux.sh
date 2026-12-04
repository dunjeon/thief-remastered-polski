#!/bin/bash
# Thief Remastered - polski patch / Polish patch (install)
# Uzycie / usage:  ./zainstaluj_linux.sh  [folder gry / game folder]
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null; then
  echo "Potrzebny jest python3. / python3 is required."; exit 1
fi
python3 -I patcher/patch.py install "$@"
