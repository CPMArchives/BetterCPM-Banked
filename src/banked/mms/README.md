# Phase D system integration, 26 December 2026

The current experimental profiles target BetterCP/M Banked 1.1 with 63 KiB TPA. Earlier checkpoints below document superseded behavior. Use disposable images only. The RomWBW build leaves MD0 available by default. The ROM stays unchanged.

## Reproduction

Use the 1.0.3 seed kit for build_banked_tpa.py, its build dependencies including cpmtools and z80asm, the cpmsim and RC2014 emulators and the stock 512 KiB RCZ80_std HBIOS 3.6.0 ROM. Run from the repository root with Python assertions enabled and a new log directory.

```
python3 tools/qualify_mms_phase_d.py "$KIT103" "$CPMSIM" "$RC2014" "$ROM" "$NEW_LOG_DIRECTORY" --jobs 4
```

The runner builds factory media from source. The profile linkers check the exact media hashes and assemble the changes into temporary images. The clean cases omit instrumentation. Other cases add guests or interrupt specific transitions. Compare summary.txt with phase-d-results.txt. The runner keeps build.log, individual outputs and console transcripts and checks the original images and ROM after all runs.

## Footprint and public accounting

| Bytes | cpmsim | RomWBW |
| --- | ---: | ---: |
| Fixed MMS component including local scratch | 512 | 506 |
| Banked service tail | 1,320 | 1,385 |
| Managed | 131,072 | 253,952 |
| Pinned | 8,704 | 8,704 |
| Initial bitmap | 128 | 256 |
| Initially free | 122,240 | 244,992 |
| Initial MAXALLOC after metadata cost | 121,984 | 244,736 |
| TPA from 0100h through FCFFh | 64,512 | 64,512 |

The fixed limit excludes banked services, existing 768-byte switcher, the temporary installer and the one-shot cold entry in 40 bytes of Bank 0. The 510-byte XSUB moves to 0C00h. STAT uses the corresponding gateway signature and revised memory layout. Use MMS INFO for dynamic accounting. The PHASE guest checks the public ledger separately from available bytes.

## Boot, ownership and recovery

Cold entry restores the CCP hook before running A0:MMSINIT on cpmsim or A0:MRECOVER on RC, ahead of the configured startup command. Keep these exact files on trusted system media. Missing STARTUP.SUB no longer suppresses the operation. cpmsim needs 16 banks and declines with 12. Ordinary warm returns leave MMS active, retire the foreground and its grants, and defer creating another identity until first use. The lifetime guest spans two COM invocations and uses a synthetic second owner to verify retained state.

On RC, explicitly invoking MMSINIT on the opt-in test profile requires a detached and empty initialized MD0. The claim checks the pinned firmware and provider, all drive bindings, directory and physical correspondence. It closes the volatile HBIOS range and checks read and write refusal across 512 sectors before using the pool. The first 8 KiB remain outside MMS because a payload there could create directory entries. This yields 248 KiB gross. The storage audit found synchronous MD0 access, with unit zero excluded from the USB read cache and selection invalidating cached state. This assumption is specific to the tested sources and cooperative callers.

Firmware cold restart can leave stale marker bytes. Each new claim proves ownership independently. Recovery of a closed driver checks the factory dispatch, marker, directory and blocked reads. BetterCP/M COLD also requires the retained provider to recognize the disk again. Recovery verifies directory readback before restoring the disabled RAMOK state to detected. Tests exercise ASSIGN and another claim. Occupied media are refused and proof text remains readable. If interruption leaves the bound closed without recovery evidence, recovery declines until firmware cold restart. No automatic claim follows recovery.

## Regression scope

The first 26 cases and two additional extension cases used the same pinned inputs. The extensions and mmsextensions runs each loaded the SDK TICK provider twice. In each cycle its Function 182 client returned 01, then 02 after MMS calls, a 64,512-byte COM load and an oversized COM refusal. Unload made the service unavailable. NDR remained listed. The runs also checked the BIOS disk vector, CPX LIST, CONFIG /SHOW and the free-byte count.

Active cases cover the service interface, arbitrary request and stack placement, grants, limits, abandoned mapping, leak cleanup, full MAXALLOC write and separate reread, command processing, SPAN, NDR, RSX LIST, STAT, PIP, TYPE, DIR and ERA. The MMF055 coexistence guest stages the existing private FDF mapper after boot and runs it during XSUB. Host checks compare the complete 327,680-byte result on each profile. This test does not install a shipping FDF driver.

The restart matrix distinguishes OS COLD, firmware warm and cold resets, interruptions, replay and a file created between claims. The xentry control deliberately demonstrates the hazard of unrestricted directory reuse. A passing control means the expected hazard was observed. Results apply to these emulators and exact media. Direct bank manipulation, other ROMs, physical interrupt timing, distribution and release approval are outside this campaign.

---

# Historical Phase D integration checkpoint, 26 December 2026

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

## Active RCZ80_std follow-up, disposable emulator only

The initial observations above describe the earlier inactive RC run. The following campaign exercises an additional opt-in build. No firmware ROM bytes or installed images change. The HBIOS working copy in RAM does change. The private bound at 80h:2D3Fh is specific to this firmware. Do not install these programs or reuse the disk edits on other images.

Use the same tools and exact inputs as above. Each invocation starts a new emulator and writes its own log. The harness boots from a private IDE image, runs recovery from STARTUP.SUB and issues MMSINIT explicitly on the active path.

```
set -e
for mode in mmsguard mmsearly mmsmarked mmsloaded mmsw mmsc mmsretired mmsopen mms
do
    python3 "$TOOLS/test_mms_integration.py" rc "$RC2014" "$IDE" "$ROM" "$mode"
done
```

The harness checks factory hashes, critical offsets, overlay lengths and the fault injection target. Its private RC builder changes the disk-loaded OS, including the switcher. The 492-byte kernel, seven bytes of pre-save code and seven bytes of scratch account for 506 of the 512 bytes at 5600h. The 768-byte application gateway is a separate existing reservation. The 510-byte XSUB image moves to 0C00h. Additional code and metadata consume managed space.

| RC ledger | Bytes |
|---|---:|
| Eight MD0 banks | 262,144 |
| Directory excluded from allocation | 8,192 |
| Eligible pool | 253,952 |
| Bitmap | 256 |
| Service reservation including marker, 68 units | 8,704 |
| INFO free after cleanup | 244,992 |
| MAXALLOC with room for initial metadata | 244,736 |

The initial allocation sweep exposed an out-of-range extent. The bitmap initializer now reloads its pointer before marking the service reservation. GETP and PUTP check the physical range separately. The harness pins the reservation to the measured layout. Review the bounds, bitmap and independent sweep expectation together if it changes.

| Mode | Observed outcome |
|---|---|
| mmsguard | Attached MD0 refused. Detached MD0 with a file refused. Reassignment and TYPE recovered the expected text. |
| mmsearly | Restart after exclusion before marker creation. Recovery refused. Firmware cold restart restored access. |
| mmsmarked, mmsloaded | Warm restart after marking or after loading before publication. Startup restored disk access with MMS inactive. |
| mmsw | Two successive active sessions and warm firmware restarts. Recovery succeeded both times. |
| mmsc | Cold firmware restart restored disk access. The old marker survived. A new claim declined and normal file operations succeeded. |
| mmsretired | Restart after consuming the marker before reopening MD0. Recovery refused until cold restart. |
| mmsopen | Restart immediately after reopening. Disk access survived and MMS was inactive. |

Ordinary CP/M warm returns keep MMS installed. The recovery path requires the closed driver sequence, fresh dispatch entry, marker and all 256 directory slots erased. It invalidates the first marker byte before reopening, checks the change, then compares all directory sectors through both access paths. A mismatched post-open read attempts to close the driver again. A new claim checks for an existing marker before changing the bound. A stale marker can prevent reuse even on an empty disk. No automatic clearing of unclaimed media is authorized.

### Full-system observations and remaining work

The active mms run checked SPAN twice, four QC passes, the combined service guest, cleanup after a leak and an abandoned mapping, a MAXALLOC write pass and separate readback in 1 KiB chunks, and four matching INFO readings. It rejected live recovery, duplicate initialization and attempted reattachment. It ran SUBMIT ASK, VER, RSX LIST with NDR, STAT MEM, PATH and a PIP, DIR, TYPE and ERA cycle. After a firmware warm restart the recovered MD0 listed no files and 248K free. The cpmsim run also verified both XSUB answers and 122,240 bytes free after cleanup. The default RC run still leaves MD0 alone.

The first STAT MEM check failed with the original factory utility. It compares 78 gateway bytes. Generate the matching BMJUMPS snapshot for the test utility as in tools/build_banked.py. The corrected run reported 64,512 bytes of TPA. Static reports are still unsuitable for pool accounting. Use the MMS INFO result.

These are emulator results. Unrestricted 256 KiB reuse remains excluded. A reset into a different OS or a skipped startup may leave the driver closed. The marker is a recovery hint, not a guarantee against arbitrary bank access. Cache quiescence, hardware interrupt timing, early source-built initialization, multi-owner lifecycle, FDF coexistence, reporting and wider regression remain open. No production activation or release is authorized.
