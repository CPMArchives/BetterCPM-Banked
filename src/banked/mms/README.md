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

## Follow-up experiment on MD0

**Do not enable unrestricted reclamation.** On the pinned emulator, an abrupt firmware cold reset makes the RAM disk accessible again while the memory contents persist. The collision control placed a zero-length file-shaped record in the first 32 bytes through a memory copy. After reset and reassignment, DIR listed POOLTEST.TMP, 0K. No file creation call was issued for it. This is a deliberately constructed counterexample. It does not estimate the likelihood of accidental directory damage.

The reduced experiment preserves all 256 directory entries. The address range available for testing is 512 − 16 = 496 sectors, or 253,952 bytes across eight banks. This is 1,984 allocation units of 128 bytes, before any metadata, code or configured RAM disk. An empty directory is mandatory. PIP created a file on a private RAM disk and the refusal case read its text back before the harness explicitly erased that test file.

### Scope of the exclusion

RCZ80_std HBIOS 3.6.0, ROM SHA-256 d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb. The runner uses a fresh emulator process and writable IDE copy per case. Only the opt-in runs include MDTRIAL.COM. Never put this test program on real media.

The runner checks the image hashes. The guest checks the BIOS bank, configuration bytes, instruction sequence, device identity, geometry, directory and correspondence between disk reads and bank copies. The latter is a consistency check because blank sectors can be identical. HBIOS md.asm routes MD_RDSEC and MD_WRSEC through MD_IOSETUP2. In the RAM copy of this build only, the experiment changes the comparison operand in bank 80h at 2D3Fh from eight to zero. This is a private firmware implementation detail, not a supported release interface. It does not change the ROM. MD0 remains enumerated. All 512 individual read and 512 write requests must return ERR_IO before issuing test payload writes. Write probes offer the existing contents. The guest writes distinct patterns via HBIOS bank copies to banks 81h–88h and rereads them after the complete write pass.

Starting with the RC command above, append exactly one mode per fresh process. Each case leaves its own integration-MODE.log. Success of a negative case means the hazard was reproduced.

| Mode | Result under test |
|---|---|
| trial | Nonempty refusal, controlled release, readback through restored driver, new file I/O |
| hold | Return to CP/M with exclusion active, run SPAN, STAT MEM and TYPE, then recheck data and rejection |
| warm | F001h while excluded. Boot loader runs again, volatile bound remains zero and MD0 reads fail |
| release | Restore the operand before F001h. MD0 reads and file I/O resume |
| cold | F002h while excluded. Boot resets the operand to eight. Data survives and MD0 works again |
| xentry | Separate disposable collision control. Cold restart exposes file-shaped data |

HBIOS hbios.asm SYS_RESWARM resets the heap and chains to the loader. SYS_RESCOLD restarts from ROM. Neither experiment models physical power loss. The tests check the ordinary disk driver, not all software that can access the hardware. The host unassigns M on a known factory configuration. No general proof of absent aliases, pending writes, direct bank users or other operating systems follows.

### Release gates

No new permanent BetterCP/M memory was allocated. The test program is transient and the modified operand already exists in HBIOS RAM. The earlier 506-byte RomWBW Phase C measurement remains an isolated result. A resident release hook and a production MMS build using this pool remain unmeasured. A 63 KiB SPAN pass does not prove a complete 512-byte integration. The normal RC build still refuses MMS.

Require a reliable firmware handoff before any production activation, including recovery when an application restarts firmware directly. Bind ownership to the physical device, check all assignments, quiesce cached I/O, prevent reattachment during ownership and demonstrate rollback on interrupted transitions. Preserve directory space or provide an independently qualified reset-safe replacement. A different ROM, directory geometry or bank map requires separate qualification.
