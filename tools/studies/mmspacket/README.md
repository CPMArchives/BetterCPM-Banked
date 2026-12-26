# Q10 · Removing page alignment from READ and WRITE

26 December 2026 · [Results](results.txt) · [Staged transfer baseline](../mmsburst/README.md)

The experiment uses a single writable 192-byte block in high application memory. DE can point to any byte from 9000h through FC40h inclusive. FC40h + 191 = FCFFh. The next byte is outside the 63 KiB TPA. Keep the usual field offsets in bytes 0–63, including the G32 handle at 48–51. Allow MMS to overwrite bytes 64–191 on low transfers. A caller can reuse the block between serialized calls. Old aligned pages work. At E0CFh, for example, the handle starts at E0FFh and the block ends at E18Eh.

The dispatcher resolves 16-bit operand addresses once per call. The old high-byte patch would select incorrect fields on a carry. Payload overlap uses the two inclusive intervals, with address wrap checked separately. A disjoint payload may share a packet page. Nonempty payloads still avoid the active stack page. Keep code, stack, interrupt context and request storage distinct. The caller must reserve all 192 bytes even when a direct transfer uses no staging. The experiment requires a valid start in 0100h–FCFFh even for zero length, so the previous one-past-end zero-length case at FD00h is excluded. Other services retain the private AA00h convention. There is no new public function number or change to MAP.

## Timing and cost

This relaxes allocation by 64 bytes and removes alignment padding. It does not enlarge the TPA. The first precise check added up to 114 T-states on short cases. An attempt to restore just a subrange failed cpmsim ADMTST with MMS FAILA. That variant was discarded. The final build preserves the complete 128-byte switcher snapshot and normal restore. A subroutine runs four LDI instructions per iteration with JP PE and a fixed initial BC of 128. This saves 576 T-states over the two former LDIRs combined, including calls and returns. The recovery path still has its full restore and comparison. Directly loading the transfer pointer into DE also saves work inside the chunk loop.

| Bytes or address | cpmsim | RC2014 RomWBW |
|---|---:|---:|
| Fixed MMS incl. scratch | 512 | 499 |
| Switcher | 768 | 768 |
| Separate XSUB | 510 | 510 |
| Post-boot storage reservation | 7680 | 7680 |
| Used after 412-byte FDF in its 512-byte slot | 99 | 94 |
| End of service before next fixed boundary | 13B8h | 13E5h |
| Contiguous gap there | 0 | 27 |
| TPA | 64512 | 64512 |

The helper sits beside FDF on cpmsim and immediately before the overlay template on RomWBW. The cpmsim boundary is exact and leaves no growth room there. Assembly, layout checks and the guarded guest tests must follow any change. No production code or ROM changed.

## What was tested

* The [placement sweep](sweep.mac) writes and reads a 128-byte pattern at each start 9000h–90FFh and at FC40h. It checks the adjacent bytes after each round trip. With a packet at 90FFh, payload addresses 90FEh and 91BFh work. The first and last occupied bytes 90FFh and 91BEh must fail in both directions. The sweep also rejects a wrapping packet start. The parent probes check FC41h, a low packet and payload bounds.
* The two [parent payload probes](../mmsbuffers/README.md) use E0CFh and ABFFh, then E000h and AA00h in a separate control. Each pair covers all 64,512 TPA bytes in both directions. Timings agree exactly between placements in the new build. The prior service is rebuilt for 1, 128 and 512-byte controls and checked against the archived source digest. The 4096-byte and larger paired controls use the prior recorded timings. Counts include the same markers. The object offset is 65,533, so even short transfers may cross a record boundary. No speed guarantee follows for unmeasured paths.
* The [timer protocol](../mmsburst/README.md) repeats 576 scheduled requests per emulator with the unaligned client, including guards at offsets 63 and 192. The IM 2 handler is synthetic and private. The caller must exclude reentry during operand patching. Firmware, serial reception, NMI and physical boards remain unqualified.
* The full fixture retains all 15 services, mapped release, two boot cycles, XSUB, 20 format trials, four image comparisons and four BIG checks per platform. The report checks generated service inputs across all new variants. Parent limitations on the private entry, caller trust and expanded emulators apply.

## Reproduce

Follow the parent setup through fdfbin and burstirq. Use assertions and fresh prefixes in tools/studies.

```sh
set -e
for v in cp rc
do
  N=pk2control bash mmspacket/test.sh "$v" control
  for m in full aligned probe short irq sweep
  do
    N=pk4$m bash mmspacket/test.sh "$v" "$m"
  done
done
python3 mmspacket/report.py pk4 pk2control
```

The report is followed by selected build and regression lines. The inherited private lab generates disposable assembly and disk images locally. Only the study sources, results and decision candidates are submitted.
