#!/bin/sh
set -eu
# Run in a new disposable work directory containing the supplied source files.
: "${SHELL_LAB:?Set SHELL_LAB to fixture root}"
PATH="$SHELL_LAB/bin:$PATH"
z80asm -fb -ostack.bin stack.mac
python3 "$SHELL_LAB/repo/sdk/banked/leaf.py" pack SHSTACK XNSH stack.bin SHSTACK.RSX --fixup 1 --large
for n in MENU FILES FILE62 GUARD ERROR DROP RESET LOST DECOY; do
    z80asm -fb "-o$n.COM" "$n.mac"
done
z80asm -fb -ohook.bin hook.mac
