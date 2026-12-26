# Fifteen-service MMS integration and memory budget

26 December 2026 · BetterCP/M Banked 1.1 · [Results and storage traces](results.txt) · [Q6–Q9 context](../../../specifications/MMS-Q6-ACCESS.md)

**All 15 services ran together on both expanded emulator profiles.** The 512-byte fixed allocation and 64,512-byte TPA survived. The existing 0800h–13FFh banked service region was too small. The test extends it down to 0400h after boot. Production needs an explicit transfer of ownership. Do not deploy the study images.

## What fits

All counts are bytes. The figures distinguish reserved space from linked bytes. They do not add the same switcher workspace twice.

| Component | cpmsim EXX | RC2014 RomWBW |
|---|---:|---:|
| Bank 0 image at 5600h | 512 | 492 |
| Additional scratch inside the same slot | 0 | 7 |
| Unused in the 512-byte slot | **0** | **13** |
| Banked image from 0400h including 163 initial state bytes and overlay template | 3,870 | 3,903 |
| Fixed helper at 13B8h–13FFh | 72 | 0 |
| Banked image plus helper | **3,942** | **3,903** |
| Shortfall against previous 3,072 bytes at unchanged boundaries | 870 | 831 |
| Remaining contiguous space in 4,096 bytes | **154** | **193** |
| Directories at 1400h–19FFh | 1,536 | 1,536 |
| Cache, scratch, backing record and shadow reservation at 1A00h–1FFFh | 1,536 | 1,536 |
| Total storage-bank reservation at 0400h–1FFFh | **7,168** | **7,168** |
| Entry stub inside existing 768-byte switcher | 6 | 6 |
| Overlay borrowed within existing 128-byte window | 106 | 98 |
| Installer COM including banked image | 4,421 | 4,228 |
| TPA through FCFFh, measured by BIG | **64,512** | **64,512** |

The cpmsim installer pads to the helper, so its bank line reports 4,096. RC loads 3,903 bytes. The service endpoints are exclusive at 131Eh and 133Fh. The fixed and storage reservations together occupy 7,680 bytes across two banks, before pool metadata. The switcher already occupies FD00h–FFFFh. XSUB is displaced. No extra service bank or ROM edit was required.

The study reserves the entire tail conservatively. Descriptor and extent caches start at 1A00h and 1B00h. The bitmap cache and masks start at 1C00h. Data and overlap staging each consume 128 bytes at 1D00h and 1D80h. The private backing record starts at 1E00h. The saved switcher window occupies 1F80h–1FFFh. Alignment holes have no general allocation guarantee. The 154 and 193 bytes could be spent only once. Neither gap alone can hold a 512-byte replacement for XSUB.

The fixed slot is present at boot. A transient installer loads the larger component after the OS is running and before any study clients. Bank 3 on cpmsim and low page 60 on RC2014 supply the storage region. Initial RC ROM boot accessed 0300h–11FFh in the monitored range. Treat this memory as live during boot. For intervals ending at client entry, the monitor saw zero writes and zero reads except the eight remaining recovery instructions or data reads following marker 241. This is path-specific evidence. It cannot establish exclusive ownership across all disks, mounts, interrupts or boot failures. A first 0300h layout left unnecessary space. Reinstallation without COLD failed on both platforms in that early trial. The final test installs once per cold session. It provides no hot-reinstallation guarantee.

## Memory available to applications

The lab supplies 65,536 logical units of 128 bytes via emulator extensions. That is **8 MiB of managed backing** in addition to system memory. A physical 512 KiB machine cannot supply that pool. The footprint formula below applies to this 8 MiB build. Smaller bitmap configurations were not tested.

| State | Bitmap | Descriptor and extent pages | Total metadata in pool |
|---|---:|---:|---:|
| Empty | 8,192 | 0 | 8,192 |
| One object in one extent | 8,192 | 256 | 8,448 |
| 1,024 objects in 1,024 extents, packed | 8,192 | 14,592 | 22,784 |
| 4,590 objects in 4,590 extents | 8,192 | 65,280 | 73,472 |

Each allocated metadata page holds 18 seven-byte records and two spare bytes. Count actual occupied pages independently. Holes and fragmentation can increase cost and exhaust the 255 extent pages before descriptor capacity. Payload rounds up separately. The largest empty-pool grant was **8,380,160 bytes**, exactly 65,470 units. The guest verified that maximum, touched the final byte via MAP and read it back via READ. It did not compare every byte in 8 MiB.

## Integrated paths

| Services | Combined test |
|---|---|
| ALLOC, FREE, MAXALLOC | Exact grant, one byte over, exhaustion, release and retry against 19 prediction snapshots per cycle |
| READ, WRITE, FILL | 300-byte pattern, fill across 64 KiB, invalid buffer and range, zero length at the end |
| COPY | In-place overlap in both directions and transfer to another object using 128-byte staging |
| RESIZE | Grow 300 to 512, shrink to 130, verify preserved prefix and original handle, refuse invalid or unavailable replacement |
| RESERVE, TRANSFER, FREEALL | Deny ordinary access to a reservation, reject stale ownership, release mixed owners, verify survival after controlled termination |
| MAP, UNMAP | Refuse low continuation and page crossing, read and change a mapped byte, reject nesting, wrong owner, other services and unbalanced release, restore mapping and recover after abandonment |
| INFO, QUERY | Compare expected global and object quantities and check on-demand owner totals through the private scan |

Each platform ran two workloads, each twice with COLD between cycles. The normalized resident source digests match across workloads on each platform. Only the initial G32 serial differs to account for eleven extra issuances before the owner workload. There were 16 successful BIG probes, 76 regression predictions and 52 owner snapshots overall. Each mixed cycle runs both recovery cases. One destroys the packet and old stack while mapped and jumps to FD06h. The other latches a controlled exit during TRANSFER before serial publication. The next guest checks that exactly one object survives and is accessible by its new owner. The test-only exit injection, installer and owner scan are private mechanisms outside the fifteen-service count.

The transient supplies the packet at AA00h, a high stack below B000h and the B000h–BFFFh I/O window. The mapping test uses 167 bytes of high client code at C000h. The reporting utility separately uses C000h–C3FFh for 1,024 bytes of owner totals. The IM2 experiment borrows transient space in the D000h region. Recovery reuses AF80h–AFFFh after abandoning the client. These are temporary TPA costs. They do not establish that an arbitrary unmodified application can call this interface. Q10 must specify client placement, entry validation, register and interrupt conventions, results, and ownership. Private counts include 24-bit offsets and 16-bit transfer lengths. The public 32-bit reporting decision remains in effect.

## Observed latency

Marker intervals in milliseconds at a reference 7.372 MHz, including instrumentation overhead. These are guest timings. They omit physical wait states. Cleanup depends on placement and other live objects.

| Operation | cpmsim | RomWBW |
|---|---:|---:|
| Abandoned mapping through pre-BIOS marker | 11.88 | 11.69 |
| Controlled transfer exit through pre-BIOS marker | 8.89 | 8.35 |
| FREEALL of 512 reservations among 4,590 objects | 490.87 | 419.07 |
| FREEALL of 3,566 ordinary objects with 512 survivors | 971.92 | 891.82 |
| FREEALL of final 512 | 193.03 | 172.61 |
| 4,590-object owner report, 16-character trial, first cycle | 755.98 | 670.84 |

Injected input arrived in order and timer acknowledgments stayed inside one simulated period during the verified report trials. The instrumented client rejected attempted reentry. That guard and IM2 test handler belong to the fixture. This result does not extend to long DI operations such as FREEALL, replacement RESIZE or maximum allocation. In particular, serial responsiveness during mass cleanup remains unqualified.

## Decisions still needed

1. Reserve 0400h–1FFFh explicitly after boot or rework the layout. The first option costs 1 KiB over Q9. Packing holes risks collisions with workspace. Another bank adds switching and consumes capacity. No service cut has been assumed.
2. Reconcile Q7.6 separate serial arrays and Q7.7 bulk compaction with the later inline G32 and linked seven-byte Q8 tables. This experiment uses the latter and measures per-descriptor chain cleanup. It cannot claim the old compactor's timing. No old decision has been silently revised.
3. Replacement RESIZE temporarily needs both allocations and another serial. Even a shrink can fail. An in-place strategy would need different failure and rollback tests. A same-size request under full occupancy was refused by this implementation.
4. Qualify cold startup, XSUB relocation, platform memory discovery, exclusive storage ownership, trusted identities, recovery stack, device faults and real interrupt coexistence. The injected paths use a trusted owner-1 fixture. The tests do not establish general asynchronous recovery, corrupt-link containment or power-failure protection. Physical RC2014 and stock unexpanded cpmsim remain untested in this study.

## Reproduction

Use a disposable checkout with Python assertions, the project Z80 assembler, a C build toolchain and the [parent instrumentation](../mmspause/README.md). Set REPO to the checkout root, PYTHONPATH to its tools directory, LAB to a fresh external fixture directory and KIT to an EmulatorKit git checkout at b145b9003d94af73f92cca7f73c0ab1c6be6951d. Extract the cpmsim and Standalone ZIPs from [Banked 1.1](https://github.com/CPMArchives/BetterCPM-Banked/releases/tag/banked-v1.1) into LAB. Put the unmodified [RomWBW 3.6.0](https://github.com/wwarthen/RomWBW/releases/tag/v3.6.0) RCZ80_std.rom there. Its checked SHA-256 is d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb. The IDE wrapper uses the standalone release with a synthesized EmulatorKit geometry header. The USB fixture is blank. No FAT or auxiliary image workload is claimed.

~~~bash
cd "$REPO/tools/studies"
python3 mmsintegrate/media.py
bash mmsintegrate/make.sh intbin
for v in cp rc; do
  for workload in single regression; do
    bash mmsintegrate/test.sh "$v" "$workload" fit
  done
done
~~~

The runner patches only temporary disk copies including directory entries for the larger installer and guests. It builds from the Q9 generators, then replaces the one-byte probe and missing service entries. The regression clients explicitly initialize BUF and LENGTH, which the older byte probes ignored. A first replay failed without those initializations. The final results include both corrected workloads. Each output directory contains generated Z80 sources, listings, terminal log and trace. The single workload also produces the IRQ event log. The monitor covers 0300h–1FFFh. Marker 204 closes boot, 201 starts a guest, 202 ends a normal guest, 203 and 205 start recovery trials, 241 precedes BIOS return, and 242–247 bracket the three mixed cleanup calls. Regression uses a separate marker sequence. Checks verify both cycles and print the normalized resident source digest.
