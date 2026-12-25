# Eight-byte transfers on expanded cpmsim

[Measurements](RESULTS.md) · [Gateway and test environment](../mmsgateway/README.md)

This disposable-image experiment changes only the cpmsim transfer path. The baseline already swaps AF for page selectors. The new loop uses EXX to switch between pointers and three payload pairs. IX carries a fourth pair. For each 128-byte record it reads sixteen groups of eight bytes with POP and writes them with PUSH in reverse pair order. The loop issues 32 mapping OUT instructions per record instead of 256, excluding setup and return. The measured change includes both register batching and the stack technique. No separate timing isolates EXX alone.

The dispatcher still restores the switcher workspace. The 105-byte overlay at FF65h–FFCDh includes a jump to a 68-byte storage helper at 0F40h. The helper saves IX, patches the temporary selector and port operands for the requested direction, and embeds the saved SP in the restore instruction. The 87-byte extra storage span includes 19 bytes of placement padding. The six-byte entry and 480-byte Bank 0 kernel are unchanged. The service retains STAGE and SAVED for record operations. No extra common payload record is used. The A800h sentinel lies inside the checked 9000h–A9FFh range.

This private interface requires a common stack, disabled interrupts and exclusive access. The loop overwrites alternate registers and temporarily redirects SP into source and destination memory. DI does not block NMI. An interrupt pushing a return address there could corrupt data. The writable overlay cannot be reentered. Production interrupt, alternate-register and recovery contracts remain open. XSUB is displaced as in the control.

## Evidence

Three matched runs per loop measured complete aligned 4096-byte calls with marker overhead removed. Writes include the existing read-modify-write path. These measurements do not predict short or fragmented request times. The earlier buffered gateway measured 367,846 and 610,557 T-states respectively in the linked gateway study.

Each variant also ran two boot cycles with the service suite, 32 live descriptors, BIG through FCFFh, intervening storage commands, workspace and sentinel checks, and the 512-region probe. The added client writes 254 patterned bytes between two guard bytes at the top of the pool. Common test code at C000h independently maps page 255, compares all 256 bytes, complements them and restores bank 1. The client validates an MMS read against the inverted pattern. This catches symmetric byte permutations that a simple round trip could miss. A separate mirrored 4 MiB control must fail the region probe. No physical machine or RomWBW runs are claimed.

## Reproduce

Prepare cpplus and the environment per ../mmsreside/README.md in a disposable copy of the studies tree. Run bash test.sh here once with a fresh lab directory name available. The runner uses sibling sources and leaves listings, traces and disposable test clients under lab. Run python3 ../report.py from lab to repeat the checks. Assertions must be enabled.
