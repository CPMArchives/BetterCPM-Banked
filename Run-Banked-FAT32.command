#!/bin/sh
set -eu
root=$(cd "$(dirname "$0")" && pwd)
lab=${BANKED_RC2014_HOME:-"$root/../PlatformLab/RC2014"}
export PATH="$HOME/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
exec python3 -B "$root/tools/check_banked_fat32.py" "$lab" --interactive "$@"
