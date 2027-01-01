# Can the CCP and its packages share a dedicated bank?

28 December 2026 • Banked 1.3.1 • Engineering experiment, independent assessment pending

**Defer deployment on both platforms.** Private execution and automatic warm reentry work under a restricted host. There is no demonstrated Bank 0 saving. The strongest use case is preserving private package state. A dedicated bank does not automatically increase package capacity, particularly on cpmsim.

The [assignment](BetterCPM-Banked-Dedicated-CCP-CPX-Bank-Handoff.md) authorizes an experiment only. The source comparison is main f4a66c59be1e3c811e97d641c0565509961434fb and the study handoff at 9015fbff25d0af5dbb884158681570c3c5ba1a62. Local study aa3ca6fd includes two additional website commits. Its diff against the pinned code contains only the handoff and its decision. No production files, installer allowlist, ROM or release media changed.

## What ran

| Configuration | Control and boundary | Automatic Mini host | TPA bytes | MMS fixed slot used | Largest additional control CPX with RCP |
|---|---|---|---:|---:|---:|
| cpmsim plain | Pass | Pass | 64,512 | absent | 12,544 |
| cpmsim MMS | Pass | Pass | 64,512 | 512 | 12,544 |
| cpmsim fallback | Pass | Pass | 63,488 | absent | 12,544 |
| RCZ80_std plain | Pass | Pass | 64,512 | absent | 4,352 |
| RCZ80_std MMS | Pass | Pass | 64,512 | 506 + 6 padding | 4,352 |
| RCZ80_std manual 6 | Pass | Pass | 63,488 | absent | 4,352 |

The control runs with the original three core owners. [Control logs](evidence/ccpbank/control.json) include simulator, ROM and disk SHA-256, hidden transient overrides, dynamic dispatch, file changes, duplicate and failed loads, initialization failure, removal, oversized COM refusal and the monitor DMA cases. The control retires the chain and initializes again after a transient. [Boundary runs](evidence/ccpbank/bounds.json) check a final 5Ah byte and prompt return separately through RET, JP 0, BDOS 0 and the BIOS warm vector. The sizes above are runtime allocations. One additional 256-byte page failed in each case, with RCP still working. The shared loader takes 2,048 + 1,536 + 128 bytes before page rounding. Its 24,576 or 16,384 byte range loses another 8,192 to RCP. A first test handler incorrectly claimed every command, including unload. The corrected recognizer and rerun are the basis of the table.

## The private path

[Explicit reentry](evidence/ccpbank/p2.json) seeds the default BCP1 image once and relocates the real 7,993-byte RCP at 4000h using all 731 carrier fixups on the host. It locates and calls the real CCP dispatch routine inside the private copy. Two small test descriptors count dispatches before RCP handles DIR /VER. Only the first command includes the image. Two later bridge-only commands verify the pointer, both counts and all 384 mutable bytes after maximum transfers. TICKTEST resolves COUNTER and returns 01. In the private handler, Function 182 fails with a private request pointer and succeeds after copying 20 bytes to 9500h in every profile. The two markers are minus and Y. This proves lookup only. Invoking the returned service from the private bank remains open.

[Automatic reentry](evidence/ccpbank/auto.json) removes the second COM from that path. A study-only Mini host in Bank 0 runs SEED once. On each warm return it reconstructs only a 143-byte cpmsim or 145-byte RomWBW bridge from its own image, switches to the private dispatcher and returns to Mini. Each of three successive BIG or MAX62 runs reaches the last TPA byte. The private count advances from 2 through 5. Before each increment the test checks two independent descriptor counters, a stored pointer, all 7,679 bytes at 6200h–7FFEh and the guard at 7FFFh. This is the largest buffer in that particular upper interval with the guard. Automatic mode deliberately refuses Function 182 in the Mini bridge. Its minus and N markers must be distinguished from the explicit test. The automatic host is 1,020 or 1,024 bytes including the bridge and original Mini functionality. It uses the existing 8,704-byte package slot.

| Address | Ownership during the trial |
|---|---|
| Private 0005h–0007h | Jump to high bridge. The rest of page zero is not a general CP/M environment. |
| Private 0100h–1DFFh | 7,424 bytes below the linked CCP, including the chain head, unqualified for other uses |
| Private 1E00h–3FFFh | Whole default slot, dispatch exercised. The test guest writes the chain head at 1886h in the lower gap. |
| Private 4000h–5FFFh | RCP allocation. Host relocation bypasses the production overlay loader. |
| Private 6000h–61FFh | Test entry, two descriptors, request, state and padding |
| Private 6200h–7FFFh | Mutable test buffer and guard in automatic mode |
| 9000h, 9400h, 9500h, SP 9FF0h | Temporary bridge, string copy, lookup packet and stack during command time. All disposable before launch. |
| Bank 0 1E00h–3FFFh | Cold staging then Mini host, still reserved during recovery. Zero bytes released. |

Mini saves its SP, copies the bridge, sets the high SP and calls 9000h. Under DI the bridge selects the trial bank, checks the signature and calls 6000h. CALL 5 uses the private jump. The console path copies the tested dollar-terminated string before switching, restores system mapping for the call, then returns to the private view. The explicit COM instead restores application mapping for that call. Mini restores its own stack before file work. Mini and the existing loader retain the FCB at 496Dh, DMA at 4B00h and the launch path through 1874h. No general private file or DMA service was implemented. These are source-level transitions, not instruction traces. Neither arbitrary string lengths nor interrupt and failure recovery are qualified.

## Physical cost and competing owners

| System | Existing allocation | Trial and effect |
|---|---|---|
| cpmsim 63K plain | 12 × 36 + 28 = 460 KiB | 13 banks, 496 KiB. Bank 12 supplies the first 32 KiB. |
| cpmsim 62K | 12 × 32 + 32 = 416 KiB | 13 banks, 448 KiB. Bank 12 supplies 32 KiB. |
| cpmsim MMS | 16 × 36 + 28 = 604 KiB | Requesting 17 failed at port 20. The disposable test borrowed RAM256 bank 11. |
| RomWBW | 512 KiB, 16 banks, three application banks | Two 16 KiB pages 40 and 41 borrowed from fresh emulated MD0. No fourth application bank. |

**The borrowed configurations are destructive to disposable RAM contents.** No physical device was used. In the MMS RomWBW run the guest explicitly releases the assignment and activates MMS on fresh MD0. Borrowing the pages in an otherwise idle process is not an allocator reservation. The other RomWBW runs also use throwaway RAM. None of these trials demonstrates exclusive production ownership. Never install this probe on live media. Stock firmware passed the control. An expanded HBIOS application pool was not available.

cpmsim uses 0 for the OS, 1 for applications, 2 for services, 3 for storage and 4–11 for RAM256. A 17th bank failed with “Try to init 17 banks, available 16 banks”. Production would have to shrink or move an owner. MMS reported 122,240 free of 131,072 bytes on cpmsim and 244,992 of 253,952 on RomWBW. Charging 32 KiB would leave at most 89,472 and 212,224 bytes before any extra metadata. These are estimates. Neither allocator was changed. A dedicated unit also competes with a future task. No per-shell copy is included.

In 16 KiB page indices, the RomWBW 63K system sees [0,1,6,7], the application [2,3,6,5] and services [4,7,6,7]. Only page 4 is exclusively service storage. It is already 512 bytes too small for the 16,896-byte pair before any services. In the other layouts a literal placement collides with the NDR leaf at 2400h, receiver at 2500h, NDR at 3000h, and service gateway at 6000h. Verification uses 6100h, 6300h and 6500h. The Bank 2 service code, RSX slots, stack and prospective updates rule out treating apparent padding as free. A repacked service bank has not been ruled out on cpmsim. Reducing TPA alone gives no extra bank.

[Regenerated maps](evidence/ccpbank/maps.json) list candidate Bank 0 holes below 6E00h after excluding overlapping uses. Totals and largest runs are 879/512, 154/14 and 916/512 on cpmsim and 930/512, 206/28 and 913/512 on RomWBW in table order. They are estimates, not allocation authority. XSUB occupies 0C00h on MMS builds. The cpmsim 63K common tail has 17 bytes plain and zero with MMS. The 62K high area is committed through FFFFh. RomWBW 63K reports 264 system-view bytes including stubs before the volume gate, with no equivalent free application tail. The probes add zero permanent common bytes.

## Recommendation

| Choice | Minimum cost and behavior |
|---|---|
| Keep reconstruction | Existing configuration. Ordered profile survives. Arbitrary private mutations do not. |
| Back declared state separately | No extra whole bank required for the prior one-byte-per-entry experiment in PR #115. Larger state, identity, removal and shell policy remain open. |
| Require a bank | Four private owners at minimum. Arithmetic core minima 160 KiB at 8000h or 172 KiB at 9000h exclude storage, RAM disk and firmware. Existing stock targets cannot all supply this without a trade. |
| Offer optionally | Keep existing minima and fall back to reconstruction. Different package lifetimes and two qualification paths. Defer until an exclusive reservation and state contract exist. |

On cpmsim, retain the control and investigate an optional reservation only if private state justifies surrendering a bank. On RomWBW, retain the control unless firmware exposes suitable pages or the owner explicitly trades MD0 capacity. Prefer testing declared state first. The arithmetic 15,872 bytes after CCP and RCP is split around fixed addresses. The current loader targets shared memory only. No largest *dynamically loaded private* CPX has been established. No increase to minimum RAM or change to state semantics is authorized.

Explicit bridge COM reentry took 67–106 ms on cpmsim and 7.893–11.807 s on RC2014 under concurrent emulation, including command echo and disk load. These figures cannot establish a speed advantage or isolate switching time. This experiment does not implement the entire default prompt, startup, nested shell restoration, ECP, associations, TCAP, history, variables, aliases, SUBMIT/XSUB, package reload on replacement, interrupted changes, monitor retirement or failed return in private mode. The public carrier, existing profile and replacement tools remain unchanged. Full private integration and physical hardware qualification remain open.

## Reproduction

Use the same 1.0.3 seed, z80asm, cpmtools, Python and emulator layout as the [runtime study](2026-12-28-banked-cpx-runtime.md). Use a fresh output directory. LAB holds Banked-linear/cpmsim and RC2014/{rc2014-usb,RCZ80_std.rom}. All probes require disposable emulators with fresh RAM.

```sh
T=tools/studies/ccpbank
export PYTHONPATH=tools
python3 -B "$T/maps.py" "$KIT" "$OUT" "$LAB/RC2014/RCZ80_std.rom"
bash "$T/control.sh" "$OUT" "$LAB" "$LOG/control"
bash "$T/run.sh" "$OUT" "$LAB" "$LOG/bounds" edge
bash "$T/run.sh" "$OUT" "$LAB" "$LOG/p2"
AUTO=1 bash "$T/run.sh" "$OUT" "$LAB" "$LOG/auto"
python3 -B "$T/receipts.py" "$LOG" "$LOG"
make test-banked-replacement IMAGES="$OUT" CPMSIM="$LAB/Banked-linear/cpmsim" RC2014="$LAB/RC2014/rc2014-usb" ROM="$LAB/RC2014/RCZ80_std.rom"
```

The [six offline replacement receipts](evidence/ccpbank/replacement.json) cover Mini installation, restoration and warm regression on five images. The two enabled RomWBW profiles used separate parallel runs of the same qualification driver. All five boot disks matched byte for byte across two builds. The decision validator used the GitHub connector copy of the family index through EDR-1122 because direct DNS was unavailable. Seven decision tests passed and one skipped. The [candidate](decisions/pending/2026-12-28-ccp-private-execution-probe.md) separates test results from product policy.

## Follow-up on sharing Bank 2

The exclusively owned 16 KiB on the 63K RomWBW layout understates the accessible service area. Page 7 also appears at 4000h–7FFFh in the service view. Its upper 3 KiB alias F400h–FFFFh, including the page switcher, gateways and firmware. Count the remaining 13 KiB once, subject to other system use. The corresponding TCAP reservation in the enabled build is D600h–DCFFh, visible at 5600h–5CFFh. cpmsim TCAP is in Bank 0. No new memory is created by the alias.

| Profile | Service address span | Linked service blocks | Reserved in span | Unassigned estimate | Largest gap | Shortfall for 16,896 bytes |
|---|---:|---:|---:|---:|---:|---:|
| cpmsim plain | 36,864 | 4,376 | 22,067 | 14,797 | 7,168 | 2,099 |
| cpmsim MMS | 36,864 | 4,435 | 22,066 | 14,798 | 7,168 | 2,098 |
| cpmsim fallback | 32,768 | 4,450 | 22,067 | 10,701 | 3,072 | 6,195 |
| RomWBW plain | 29,696 | 4,450 | 22,067 | 7,629 | 2,304 | 9,267 |
| RomWBW MMS | 29,696 | 4,509 | 23,858 | 5,838 | 2,304 | 11,058 |
| RomWBW fallback | 32,768 | 4,450 | 22,067 | 10,701 | 3,072 | 6,195 |

Linked totals sum the leaf engine, NDR leaf, receiver, 512-byte NDR image, gateway continuation, verification and hash blocks. They include embedded data and exclude optional providers, workspace and alias charges. Reserved includes those blocks within their installed ranges. These are static address reservations for preserving the current layout across operations. They do not measure simultaneous live bytes. Unassigned includes even page zero and small gaps and has not been tested for reuse.

The [address ledger](evidence/ccpbank/services.json) follows the cold copies in src/banked/bridge.mac and tools/build_banked_modules.py, the two NDR destinations in tools/build_banked.py, the slot math in src/banked/rsx-leaf.mac and src/banked/rsx-package.inc, and the alias test in tools/build_banked_tcap.py. Run python3 tools/studies/ccpbank/services.py "$OUT" after maps.py. The seven records reserve 1,848 bytes. Each ordinal selects either a 256-byte compact page or a 768-byte extended allocation. The two fixed address ranges therefore cover 7,168 bytes while active allocations can total at most 5,376. SHLL uses one extended allocation within this total. Input, carrier workspace and rollback occupy another 3,712 + 512 + 1,851 bytes for loading and recovery.

An experimental repack could use seven uniform 768-byte slots and move the input stream to temporary storage outside Bank 2. The theoretical saving of 5,504 bytes would put cpmsim 63K 3,405–3,406 bytes ahead before new code, relocation, stack and staging costs. Both fallback builds would still be 691 bytes short. RomWBW 63K would still be at least 3,763 bytes short. Changing ordinal addresses requires rechecking stale gates, held references and rollback. No repack or policy change is authorized.
