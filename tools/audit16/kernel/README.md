# Reproduce the Banked 1.6 boundary study

Run at repository root with assertions enabled. Use the [Phase A](../../../docs/engineering/2026-12-31-banked16-audit.md) released 1.5 output tree as CONTROL (profiles/{mode}-out/{platform}-{size}/new.json and composed/{mode}/{platform}-{size}/*.img). Use the same cpmsim runtime source tree, built RC2014 simulator source directory and RomWBW ROM as Phase A. The observer uses the existing C build toolchain, z80asm, cpmtools and Python 3. Use absolute paths.

```sh
set -e
export PYTHONPATH=tools:tools/ccp15
s=tools/audit16/kernel
w=$(mktemp -d)
python3 -B "$s/inventory.py" "$CONTROL" "$w"
python3 -B "$s/calls.py" "$CP_SOURCE" "$CONTROL/composed" > "$w/cpmsim.jsonl"
python3 -B "$s/calls.py" "$RC_SOURCE" "$CONTROL/composed" "$ROM" > "$w/romwbw.jsonl"
python3 -B "$s/trace.py" "$w" "$w"
```

To replay the recorded intervals alone, unpack evidence.zip into a temporary directory and run trace.py with that directory as both arguments. It regenerates calls.csv and the archive in that directory. Compare calls.csv with the published file. A new boot may visit different polling paths. The checks test the entry addresses and exclusion ranges, independent of total address counts.

* inventory.py checks metadata and hashes before testing byte patterns in the staged modules of the driver disks. owners.txt supplies the source review. Fields are separated by vertical bars. A caller is a class of clients, not every call site. The media listing is for driver disks only.
* calls.py adds CONTRACT.COM to a temporary copy. Each line of JSON gives the source image hash before insertion, profile and ten marker intervals. Each interval records two arrays of half-open decimal PC ranges, Bank 0 followed by Bank 2. Markers use BC A501h through A50Ah and A500h at application address 0103h. Only addresses below 8000h are recorded. No guest tracing code is installed in system components.
* The guest checks the line length, file open, sequential read, first byte and close. The harness requires the input prompt, success string and returned command prompt. Status and query calls exercise routing without checking all register results. The final print and warm start lie outside the markers. No timing claims follow from this instrumentation.
