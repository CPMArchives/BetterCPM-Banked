# Phase D integration checkpoint, 26 December 2026

Experimental 1.1 media integration based on Phase C at 7c1f15a09298a3fe80e6037e4c4119c187b34861. No release artifacts. The boot media, emulator binaries and ROM stay external. The harness checks input hashes, assembles the Z80 guests and creates temporary writable disks. Use the 1.1 63K cpmsim factory drive and RCZ80_std HBIOS 3.6.0 with the corresponding 1.1 IDE disk. Put z80asm on PATH and run from a scratch directory with the tools directory on PYTHONPATH.

```
python3 "$TOOLS/test_mms_integration.py" cp "$CPMSIM" "$DRIVEA"
python3 "$TOOLS/test_mms_integration.py" rc "$RC2014" "$IDE" "$ROM"
```

The two commands write integration-cp.log and integration-rc.log respectively. Use only the harness-generated images. MMSINIT relies on the exact system layout and must never be copied to another system.

## Observations

Both stock emulators booted and ran a 64,512-byte SPAN.COM twice, checking every byte after the short test code through FCFFh. VER reported 63K. Both created, listed and erased TEMP.TXT, then reported NO FILE. RSX LIST, PATH, TYPE, STAT MEM and INFO returned to the prompt. The first run stopped at ERA confirmation. The harness now answers that prompt only on the disposable disk. The RC transcript parser initially assumed M:= appeared once. Both deletion and query print it.

### cpmsim

The stock 1.1 runtime rebuilt from its release source ran the active service. The fixed image measures 512 bytes at 5600h. The 510-byte XSUB image moves to 0C00h. Boot requests 16 banks instead of 12. This profile uses 32 KiB per additional bank below the 9000h split. Units 0 through 1023 map into banks 12 through 15. The bitmap uses one 128-byte unit. The 1,282-byte tail puts the bank 15 reservation at 68 units, starting at physical offset 0380h. Initial free space is 131072 − 128 − 8704 = 122240 bytes. The OS gateway, temporary 6,618-byte installer and private allocations are separate from the fixed component.

STARTUP.SUB ran MMSINIT before NDR. A second invocation declined. The public request and stack guest passed before and after both a leaked allocation and an abandoned mapping. The limits guest allocated MAXALLOC and verified the next prediction was zero. The combined service guest passed, including synthetic owner/grant operations, injected I/O failure and mapped access. Four INFO samples returned 0001DD80h. This polling build does not qualify the Phase C synthetic interrupt path. STAT MEM still describes the original common space as free. Do not use that output to allocate memory.

### RomWBW

The unmodified firmware reported 16 RAM banks, three application banks and a 256 KiB MD0. On a private boot, assign MD0 to M, copy BANKED.TXT to M:PROOF.TXT, read firmware sector zero, remove M, query M and repeat the firmware read. Both reads succeeded, including while M:= had no target. Reassigning M showed PROOF.TXT again and TYPE displayed the test text. This checks visible text, not a whole-disk comparison. MDPROBE only queries, seeks and reads. It never claims RAM. No active MMS was installed on this target.

In src/banked/romwbw/ram-disk.inc, RAMPROBE checks unit zero and RAMIO uses HBIOS. RAMUNIQ checks BetterCP/M assignments. In the corresponding HBIOS md.asm, MD_RESET simply returns success and MD_CAP uses the saved RAM disk size. No supported unit-release operation was identified in the inspected interface. Drive removal alone leaves firmware access possible. A read proves the route still exists, not that firmware spontaneously writes or that takeover is impossible.

## Open integration gates

Establish exclusive ownership across firmware access, assignment, restart and recovery before repurposing MD0. Preserve existing files and reject uncertain states. A disabled M drive is insufficient. A future MMS-backed disk would be a separate storage backend. No CONFIG switch ships here.

Keep this work in draft. Outstanding work includes early production initialization independent of STARTUP.SUB, cold and recovery paths, real principal issuance and retirement beyond one foreground session, STAT reporting, XSUB/FDF coexistence, RSX and wider regression, active RomWBW testing and hardware qualification. Reconcile the boot-image edits with the source build before distribution.
