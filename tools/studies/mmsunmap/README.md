# Q10.1 · UNMAP through the existing high BDOS entry

26 December 2026 · expanded cpmsim and RC2014 RomWBW 3.6.0 emulators · [checked results](results.txt)

The original handler cannot release the mapping merely by calling it at its high address. The existing jump slot can be reused. No additional permanent common entry is needed. Both trials retain the private six-byte MMS switch stub from [the integration study](../mmsintegrate/README.md). Neither installs an ordinary public MMS function in BDOS.

## Control

SNAP.COM copied the live application switcher and page zero before BDOS file output. On both systems 0005h contains C3 00 FD. The JP at FD00h targets FE90h on cpmsim and FD9Ah on RC2014. The original six-byte MMS stub is at FFEFh or FD8Ch respectively.

With the original dispatch and an active mapping, the high client called FD00h with C=190 and B=14. These are fixture values only. Markers 206 and 207 bracket this call. Neither platform accessed the monitored storage region during it. Only RC2014 showed the original three BDOS jump bytes afterwards (208). On both platforms the original private UNMAP still succeeded (209). Its success requires an active mapping. Reappearance of those three bytes alone cannot establish cleanup.

## Routes

During successful MAP the dispatcher saves the two bytes at FD01h and temporarily changes them. The JP opcode and page-zero contents are untouched. The high test routine tail-jumps to FD00h from a CALL, preserving the caller's return address. The active dispatcher checks C, B and owner. Controlled exit also restores the old target, including the exit path that never opened a mapping.

* **Alias** points at the existing MMS stub. The caller must supply the internal dispatcher address in HL. The stub jumps through HL before validation. A bad value could transfer control to unrelated code.
* **Bound** points at six bytes immediately following the temporary recovery adapter in the same shadowed window. They load HL and jump to the existing MMS stub. The test deliberately supplies FFFFh in HL. No new public entry or permanent common allocation results. This variant does introduce six temporary instruction bytes.

| Resource | cpmsim | RomWBW |
|---|---:|---:|
| Switcher including borrowed work area | 768 | 768 |
| Fixed MMS including scratch, ceiling 512 | 512 | 499 |
| XSUB in separate Bank 0 slot | 510 | 510 |
| Alias banked increase / remaining gap | 37 / 117 | 37 / 156 |
| Bound banked increase / remaining gap | 43 / 111 | 43 / 150 |
| Verified TPA | 64,512 | 64,512 |

The gap is before the fixed cpmsim helper or the end of the RC service region. The fixed allowance does not include the storage-bank library. The high-memory test code, stack, packet and 1 KiB comparison copy are transient.

## Checks and limits

For each route and platform, a separate run made 256 MAP/UNMAP round trips with BDOS Function 12 before and after each pair. The high client requires the mapped bytes at 0005h to differ, verifies the redirected target, compares SP and checks all 768 switcher bytes plus all 256 page-zero bytes on return. One 1,024-byte copy and comparison wraps from FFFFh to 0000h. Any mismatch exits the loop. Marker 208 confirms completion. The 207 intervals include verification. The bound route added 20 T-states there and 126 in the intervening 206 intervals, or 146 per repeated pair in this fixture.

The full runs retain all fifteen services, exercise incorrect owner, nested access, invalid subfunction, controlled abandonment with a damaged stack and packet, and controlled transfer exit. The bound route also rejects a wrong function selector. A repeated unbalanced release uses the private dispatcher after restoration. Ordinary BDOS calls are prohibited while mapped. The earlier 412-byte FDF mapper and 84-byte transient compiler helper run against the twenty-format suite, four XSUB scripts and four full file comparisons per combination. This does not repeat the separate modified MMF015 case.

The tests assume a trusted owner byte, high packet at AA00h, high stack, exclusive workspace and DI during mapped execution. The test knows FD00h and checks the installed jump. Public discovery, RSX or other interceptors, arbitrary buffers, arbitrary interrupts, power loss and physical hardware remain open. Do not call a guessed entry from application code.

## Reproduction

Follow [the parent setup](../mmsids/README.md) through fdfbin. Run in tools/studies with fresh output names and Python assertions enabled. Only disposable media are written.

~~~bash
set -e
for v in cp rc; do
  N=snap bash mmsunmap/test.sh "$v" snap
  N=control bash mmsunmap/test.sh "$v" trial control
  for mode in trial bound; do
    N=loop$mode bash mmsunmap/test.sh "$v" "$mode" repeat
    N=full$mode bash mmsunmap/test.sh "$v" "$mode" full
  done
done
python3 mmsunmap/report.py snap control looptrial loopbound fulltrial fullbound
~~~

The archive appends selected build and verification lines from the four full runs. Earlier size lines describe intermediate builders.
