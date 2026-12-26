# Three-level CONFIG association compatibility

This cross-check adds the equal-count observer to the separate three-level association experiment on disposable 63K guests. It does not extend the association result to four levels. The four-level ECP result uses the native stress profile described in the [main study](README.md).

## Reproduction

Use the association study with Git tree `cbcfe33cd3e591476ee55134bb9d2748416a9929` for `tests/assoc13` and its sibling queue integration patch. The local study revision was `d99c0feda1c49651ee41fb79064ab8fcc2cdcf3c`. The staged source matched a fresh archive of `4dec2c0acb425d8dfdd559eef104b952f82d4667` with both patches applied. Use the study's seed, reference SUBMIT, emulator setup and normal assertions.

Run the study's `reproduce.py` with `--build-only` in a new work directory. Retain the control builds. Set EQUAL to the absolute directory containing this note and run from the staged work directory.

```sh
set -eu
python3 "$EQUAL/prepare.py"
export BCPM_SHELLS=1
for target in cpmsim romwbw
do
    python3 build.py "$target" 63
    python3 cases.py "$target" 63
    for fault in 1A 1R 2A 2R 3A 3R
    do
        python3 cases.py "$target" 63 "$fault"
    done
done
```

## What to check

Compare common, fixed MMS and MMS entry against the same target without the observer. The file adapter grows by three bytes. The 104-byte observer occupies 0580h through 05E7h in Bank 0, clear of the sequential overlays. Fixed slot sizes below include six bytes of padding on RomWBW.

Each numbered case interrupts the first BIOS write in that queue phase. Abort must produce zero executions of the first child. Retry must produce exactly one. A subsequent fresh submission must run once in both cases. Check the output lines separately from echoed commands. The shell must return to A4. The main session also exercises a maximum-size program inside the third shell, a nested script, a missing handler, Ctrl-C, an occupied queue and MMS availability after unload.

## Results

Both main sessions and all twelve interrupted sessions passed. Across the 91 main commands, the nested script completed before the first pop and the missing handler returned through all three shells. Both guests returned to their initial free-memory counts. The summary lists component sizes and SHA-256 digests, selected console marker counts, and child executions per fault. TARGET-NEST includes the echoed command and its output.

~~~text
cpmsim
common 719 6e54189019649ed0716f6ee915d5cb736f994a22f6e889fbb1feff8de2a1b9cc
mms-entry 9 ab2162717994c5061a5bb70be75c0c9513de59035306e597ab45ba66c69bf30b
mms-fixed 512 9f7a315be22e999cda4a29b5863368d55a2ac4900e24610e5322e144fde2c82d
watch 104 ed0914c501eec1fadf26fe08c9443b8042befdb05939faf215a54198c6c1bc29
files 568 eedd6b59262b853a3113b31b868ae1dce7d9741b48ed7f18c7c2eed2478ac75f
Main commands 45 MMS before and after 0001DD80h 0001DD80h
Push 3 3
Pop 1 3
PASS 64512 through FCFFh 5
TARGET-NEST 2
QUEUE BUSY 1
ABORT NOW 1
1A first 0 fresh 1
1R first 1 fresh 1
2A first 0 fresh 1
2R first 1 fresh 1
3A first 0 fresh 1
3R first 1 fresh 1

romwbw
common 1186 bfbbd135cf3f8001114c4670e77f7b91377c86169c062360f35c85023327faf4
mms-entry 9 ab2162717994c5061a5bb70be75c0c9513de59035306e597ab45ba66c69bf30b
mms-fixed 512 8d5ee6fb88250822852fbe042cf0500cc67c05a4ac94539180959340a70bc031
watch 104 f2f731e7cd83439b07b45d57f5add1be6f73399e9322d50c0c8082fad6dd7fe4
files 562 ecfe10df21424a04c3a8688c043d327187e5a15b170735b55819b111b45f2c20
Main commands 46 MMS before and after 0003BD00h 0003BD00h
Push 3 3
Pop 1 3
PASS 64512 through FCFFh 5
TARGET-NEST 2
QUEUE BUSY 1
ABORT NOW 1
1A first 0 fresh 1
1R first 1 fresh 1
2A first 0 fresh 1
2R first 1 fresh 1
3A first 0 fresh 1
3R first 1 fresh 1

~~~
