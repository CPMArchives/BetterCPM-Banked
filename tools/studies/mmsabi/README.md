# Q10.3 · MMS service selection through BDOS

26 December 2026. [Measured results and hashes](results.txt) · [Guest generator](build.py) · [Wrapper controls](wrapper.mac)

Both conventions passed the same service workload on disposable Banked 1.1 cpmsim and RC2014 RomWBW 3.6.0 images with the expanded study emulators. No ROM edits. This compares selector transport. The owner has not selected a production ABI.

| Resource | C | B |
|---|---:|---:|
| Selector | register B | byte at DE + 47 |
| Added storage bank code, either platform | 118 | 122 |
| Gap left, cpmsim | 409 | 405 |
| Gap left, RomWBW | 436 | 432 |
| Instrumented mixed client, bytes | 1,433 | 1,445 |
| Bare cpmsim, 47 operations in T-states | 15,757,504 | 15,759,237 |
| Bare RomWBW, same workload | 15,348,293 | 15,350,026 |

Both use a 21-byte experimental dispatch patch in the existing 24-byte system slot at 13E8h, replacing the three-byte discovery redirect. Other calls continue to the strict discovery handler. Both use two more bytes after the six-byte switch stub in the existing 768-byte region, at FFF5h or FD94h. The 512-byte fixed MMS budget counts the same components as mmssig. cpmsim uses 512, RomWBW 492 plus 7 scratch. XSUB occupies its separate 510 bytes. Each build ran BIG twice through FCFFh (64,512 bytes), with COUNTER installed and after unloading. The dispatch bytes outside the fixed MMS allocation are real costs.

## What ran

Ordinary calls execute CALL 5 with C=190 and DE=AA00h. The experimental patch threads a return through the existing switch stub using the shared application stack. MAP temporarily redirects FD00h. UNMAP calls FD00h directly with DE=FFFFh in C or a still-visible block in B. Selector numbers 0 through 14 follow the service order in results.txt. Callers test A explicitly. The mixed fixture checks IX and IY, stack balance on common calls and release, data, mapping and failure cases. The two extra probes before each release request INFO while mapped and UNMAP with a wrong function. Both must fail and leave the mapped entry intact before real release. An initial relative branch exceeded range after adding these probes. Both final clients use absolute branches to NOOS.

Four passes per build cover bare dispatch, COUNTER.RSX loaded, a synthetic page-zero forwarder invoking the resolved TICK service sequentially before each ordinary call with saved registers, and after unload. The displayed hexadecimal counter goes from 02 through 31 including the final COUNT. Mapped calls bypass page zero. This tests coexistence and forwarding, not nested BDOS execution. Each pass has 47 timed service attempts including expected errors, one separately timed invalid selector and four additional mapped refusals. Timing includes selector setup and marker overhead. B adds 37 T-states per ordinary call and 34 per release in all four phases. The difference depends on preparing the selector every time. Prebuilt requests could change it.

A second synthetic forwarder overwrote B. Changing it to FFh rejected INFO in C. Changing it to 10 decimal made an invalid selector succeed as INFO in C. B kept the intended result in both directions. This is a compatibility control. No observed COUNTER defect. Both designs still depend on C and on DE for ordinary arguments.

## Limits

The shared test block uses the existing internal fields with space for the selector inside the 192-byte workspace. Offset 47 is an experiment, not a proposed minimum block size. B fetches that byte before validating DE. A production B must validate the range first and define how mapped release works if the block is displaced. C requires forwarders to preserve B. The current fixture accepts only AA00h for ordinary requests and uses a writable stack at B000h, interrupts initially disabled. It does not qualify arbitrary stack or block placement, final G32 serialization, a full error taxonomy, foreign interceptors, reentrancy or physical machines. The snapshot compares FD00h through FFFFh and page zero. Four cpmsim locations differed on every release, including the saved stack location FF0Bh. No differences appeared on RomWBW. The checker limits the allowed differences. Exact preservation on cpmsim remains open.

## Reproduction

Follow [the integration setup](../mmsintegrate/README.md) and [FDF emulator build](../mmsfdf/README.md) with the [signature study](../mmssig/README.md) environment, fresh disposable media and Python assertions enabled. From tools/studies run the following.

~~~sh
set -eu
export LOGS="$LAB/abi-logs"
mkdir -p "$LOGS"
for v in cp rc; do
  for c in C B; do
    N=checked$v$c bash mmsabi/test.sh "$v" "$c" >"$LOGS/$v$c" 2>&1
  done
done
python3 mmsabi/report.py checked
~~~

The generated integrate-checked directories contain assembler listings, media, traces and transcripts. The report verifies the guest messages and trace sequences. The earlier mmssig cold and FDF suites were not repeated here.
