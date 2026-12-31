# Reproduce the released association failure

Use disposable media only. Run at repository root with Python 3 assertions enabled, cpmtools, z80asm and the Phase A emulator build tools. Place the published cpmsim, Standalone and Standalone-MMS ZIPs and SHA256SUMS in a fresh directory W. Use absolute paths. CP is the cpmsim executable built from the release runtime, RC the built RC2014 emulator and BIOS the RCZ80_std.rom file. SRC and RCSRC are the respective runtime and simulator source directories. The Phase A cpmsim observer uses its compatible runtime source layout. Build observers in fresh paths without spaces.

```sh
set -e
export PYTHONPATH=tools/audit16:tools:tools/ccp15
s=tools/audit16/assoc
python3 -B "$s/media.py" "$W"
python3 -B "$s/fit.py" "$W"
python3 -B "$s/check.py" "$W"
python3 -B "$s/run.py" "$CP" "$W" "$W" factory-mms:c:8 factory-mms:direct:8
ROM="$BIOS" python3 -B "$s/run.py" "$RC" "$W" "$W" factory-mms:c:8 factory-mms:direct:8
```

The checker validates the committed evidence. The runner prints fresh JSON lines to stdout. Repeat each pair for factory-63, 63-tcap and either factory-62 (cpmsim) or 62-basic (RomWBW). Prefix either invocation with WARM=1 to substitute JP 0 for RET. Use factory-mms:b:8 and factory-mms:s:8 for B and SUB. The latter is a synthetic handler, not a real SUBMIT queue. Use 255 for a full line. The harness waits for each echo and omits the extra carriage return on a full buffer. The direct program reads A4's file, while the association selects A7's copy. The guest checks open and close and reports the input count. The scripts check the prompt and VER response separately.

For byte traces use the binaries printed by the following commands in place of CP and RC. The observers only read guest state and append records to the disposable host directory. The runner retains the last 14 observations. Polling times and terminal tails may vary. No timing comparison is intended.

```sh
python3 -B "$s/observe.py" "$SRC" "$(mktemp -d /tmp/cp.XXXXXX)"
python3 -B "$s/observe.py" "$RCSRC" "$(mktemp -d /tmp/rc.XXXXXX)" rc
```
