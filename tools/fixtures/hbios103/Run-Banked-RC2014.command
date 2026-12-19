#!/bin/sh
set -eu
cd "$(dirname "$0")"
base=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
trap ':' QUIT
cp Banked-RC2014.ide "$work/session.ide"
cd "$work"
echo 'At Boot [H=Help] type 2 and press Return. Ctrl-\ exits and discards disk changes.'
"$base/rc2014" -b -a -f -r "$base/RCZ80_std.rom" -i session.ide
