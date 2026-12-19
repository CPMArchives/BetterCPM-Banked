#!/bin/sh
set -eu
cd "$(dirname "$0")"
base=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export XDG_CONFIG_HOME="$work/config"
cp Banked-HBIOS.img "$work/session.img"
cd "$work"
case ${1:-} in
  --recovery)
    # Private driver request byte at LBA 8 + 20, after any IDE header.
    printf R | dd of=session.img bs=1 seek=4116 count=1 conv=notrunc 2>/dev/null ;;
  '') ;;
  *) echo "Usage: $0 [--recovery]" >&2; exit 2 ;;
esac
echo "Temporary disk. Close this terminal to end the session. Changes are discarded."
"$base/romwbw_emu" --romwbw="$base/emu_avw.rom" --disk0=session.img --boot=2 --no-config --strict-io --escape=none
