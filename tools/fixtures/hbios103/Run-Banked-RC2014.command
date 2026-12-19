#!/bin/sh
set -eu
base=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
trap ':' QUIT
usage() {
    echo "Usage: $0 [--recovery] [--sigm FOLDER | --mmi008 IMAGE]" >&2
    exit 2
}
cp "$base/Banked-RC2014.ide" "$work/session.ide"
if [ "${1:-}" = --recovery ]; then
    printf R | dd of="$work/session.ide" bs=1 seek=5140 count=1 conv=notrunc 2>/dev/null
    shift
fi
case ${1:-} in
  --sigm|--mmi008)
    [ "$#" -eq 2 ] || usage
    python3 -B "$base/sigm_media.py" "$work/session.ide" "$1" "$2" ;;
  '') [ "$#" -eq 0 ] || usage ;;
  *) usage ;;
esac
cd "$work"
echo 'At Boot [H=Help] type 2 and press Return. Ctrl-\ exits and discards disk changes.'
"$base/rc2014" -b -a -f -r "$base/RCZ80_std.rom" -i session.ide
