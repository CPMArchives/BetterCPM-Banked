#!/bin/sh
set -eu
cd "$(dirname "$0")"
base=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
trap ':' QUIT
cp Banked-RC2014.ide "$work/session.ide"
cd "$work"
case ${1:-} in
  --recovery)
    # Private driver request byte at LBA 8 + 20, after any IDE header.
    printf R | dd of=session.ide bs=1 seek=5140 count=1 conv=notrunc 2>/dev/null ;;
  '') ;;
  *) echo "Usage: $0 [--recovery]" >&2; exit 2 ;;
esac
echo 'At Boot [H=Help] type 2 and press Return. Ctrl-\ exits and discards disk changes.'
"$base/rc2014" -b -a -f -r "$base/RCZ80_std.rom" -i session.ide
