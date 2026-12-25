# Managed MAP and UNMAP on the 63 KiB profiles

[Measurements](RESULTS.md) · [Guest application](high.mac) · [Resident dispatcher and mapping](map.mac) · [Q6 baseline](../mmsq6/README.md)

## Finding

A cooperating application can use a direct pointer while its executing code and live stack remain continuously addressable. This works when those regions are outside every window used by the gateway and the mapping. It does not keep an arbitrary application entirely visible. The low bootstrap, page zero and other data there disappear temporarily. Their backing bytes remain intact. The MAP routine neither moves code nor relocates the stack. The test loads the mapping-aware portion of the application high before calling MAP.

| Address or resource | Expanded cpmsim | Expanded RC2014 RomWBW |
|---|---|---|
| Window replaced during direct access | 0000h–8FFFh | 0000h–3FFFh |
| Object bytes addressable in a single page | 32 KiB | 16 KiB |
| Additional area temporarily switched by gateway | None | 4000h–7FFFh |
| Code and stack of test client | C000h, stack below B000h | C000h, stack below B000h |
| Switcher region | FD00h–FFFFh | FD00h–FFFFh |

The cpmsim private segment is 36 KiB. Its upper 4 KiB is outside the managed 32 KiB page and remains unavailable to the original application while mapped. Both profiles use the same conservative high-memory convention. The tested limits are specific to these builds. Neither machine needs a new emulator modification beyond the earlier study adapters. The RC2014 harness checks its original ROM digest. These results are for expanded emulators, not stock memory capacities or a physical board.

## Private test interface

The ordinary 12 services retain their operation numbers. The test uses 12 for MAP and 13 for UNMAP. These numbers are experimental. The client calls the 21-byte entry routine at C003h with C as operation. It tail-jumps through the exposed six-byte switcher stub. The dispatcher sees the real caller return address. The 30-byte packet is fixed at AA00h. Fixing the packet address and shortening the EXX preparation routine made space for mapping without adding another common scratch allocation.

- MAP takes OWNER, OBJECT, unsigned 24-bit byte OFFSET and unsigned 16-bit LENGTH. It accepts exactly the requested nonempty range or fails with carry. On success DE is a temporary pointer and BC is the byte count. Address zero is a successful pointer when carry is clear. No bank selector is passed to the client.
- The entry routine rejects an entry SP outside AD00h–FCFFh before bank selection. The storage dispatcher checks that the direct continuation is in 9000h–FCFFh before granting access. A low continuation with a safe stack can transiently disappear during validation, but control does not return to it until the application bank is restored. The caller must keep the stack, code, live data and packet disjoint, with adequate growth room. These checks do not validate all future jumps or stack use. The entry routine is part of the private client library. A raw call bypassing it is unsupported.
- ACCESS and BOUNDS check ownership, reservation and exact length. The Bank 0 resolver additionally calculates the inclusive byte limit from the physical record start through the nearer page or extent end. The 16-bit zero span represents 65536 records. The storage code checks the intra-record displacement plus length minus one for overflow and against that limit. Crossings are rejected even if the next physical extent happens to be adjacent. Split the request or use READ and WRITE.
- One mapping is active globally. Until a matching UNMAP, all ordinary calls, nested MAP and wrong-owner UNMAP fail and reselect the original view. UNMAP without a view fails. Successful UNMAP restores the application mapping and the saved 128-byte switcher workspace. Writes are in place. There is no deferred write-back. The returned address loses its meaning when the mapping ends.
- This is a trusted, exclusive, interrupts-disabled experiment. The client must unmap before calling BDOS, BIOS or other services, leaving the high code, exiting or switching tasks. The client cannot use page-zero vectors while mapped. Ordinary applications retain the copy interface. Raw port access and adjacent bytes beyond the returned interval remain physically accessible. No crash cleanup, revocation, interrupt-enabled mapping, stale-owner protection or malicious caller containment is established.

## Implementation and space

The resolver in limit.mac adds 29 bytes on cpmsim and 31 bytes on RC2014. The latter includes seven more scratch bytes in the fixed total. Normal transfers continue using EXX, optional record DMA or LDIR. For MAP the dispatcher changes the temporary gateway's return instructions to preserve the calculated span and skip copying. After validation it replaces those three bytes with OUT and RET. It remembers the selector and restores the window shadow on release. Failure before activation restores the workspace immediately. RC2014 restores its second page before the application resumes.

The entire 128-byte shadow remains in the storage bank. The 512-byte constraint covers the fixed Bank 0 slot only. XSUB is displaced. The private installer and test code are transient. The 596-byte high client contains the checks and workload as well as the 21-byte entry routine. The 63 KiB TPA measures program capacity with no active map. It is not an additional address space alongside a mapped page. With one or two storage bytes left on cpmsim, a general packet pointer, error recovery or growth could require a different layout.

## Tests

The low client loads the high routine and tries a low return address. The high routine tries a stack at 7000h and restores its test stack before attempting valid operations. It scans 4096 bytes, verifies an address-zero success, checks SP while mapped, writes through a pointer, rejects nested MAP, FREEALL and wrong-owner release and confirms visibility through READ after UNMAP. It rejects duplicate release, wrong owner, zero length, page crossing and past-end access. It maps and writes the final byte of the 8 MiB pool, then checks an unaligned 4096-byte mapping at offset 25. A second allocation layout leaves only physical units 0 and 65535 free. One 256-byte MAP must fail. Mapping the second half alone succeeds and a subsequent READ verifies the change. The test compares the high code against its original bytes except for one mutable diagnostic byte. The outer harness checks application entry restoration, switcher data and sentinel regions.

Markers 232–233 time MAP, a 4096-byte comparison and UNMAP. Markers 230–231 time the unaligned pair with pointer checks. Both include caller instructions. The earlier Q6 READ study used a different kernel and comparison loop. Its times are historical context, not a matched speedup claim. The larger regression runs the 12-service suite, storage commands, 32 live slots, BIG and COLD. An independent alias control must fail before the mapping checks.

## Reproduce

Use a disposable sibling studies tree with the mmsreside cpplus and rcplus, and the mmsbankdma cpplus. Set the same LAB and PYTHONPATH and leave assertions enabled. Run bash test.sh once from a fresh copy of this directory. The harness assembles Z80 code and modifies disposable disk images only. Run python3 report.py there to recheck logs and traces. The aliases cp, dma and rc denote the software cpmsim, accelerated cpmsim and RomWBW builds.
