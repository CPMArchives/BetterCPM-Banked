# Reserving a service mapping during MMS initialization

26 December 2026 · Banked 1.1 · [Option B](full.txt) · [Option C](cache.txt) · [Controls](../mmsbulkio/README.md)

## Result

Both bulk variants passed on expanded cpmsim and emulated RC2014 with the unchanged RomWBW 3.6.0 ROM. Keep B provisionally and preserve C. Relocation provides room for either. It requires separately owned memory. No increase in physical RAM or TPA follows.

|Interrupt-enabled build|cpmsim|RomWBW|
|---|---:|---:|
|Fixed allocation used, including scratch|512|492 + 7|
|TPA measured twice per boot|64,512|64,512|
|New private mapping charged|32,768|16,384|
|Old storage span checked after use|7,268|7,268|
|B dispatcher through overlay template|4,301|4,346|
|B contiguous tail in new mapping|20,112|3,683|
|C contiguous tail in new mapping|20,046|3,617|

The tail is address space from the exclusive code end to 8000h or 4000h. It excludes lower holes and is an arithmetic layout margin. The assembler in this common experiment still caps the body at 4000h on both targets. No additional code was tested in the tail. A firmware allocator granting only 32 KiB pairs could double the RC charge. Even crediting every old byte as reusable, the dedicated mapping costs 25,500 or 9,116 more bytes respectively. Existing storage consumers may constrain that credit.

## Initialization and ownership

The fixed kernel is in the boot image. The study initializes the larger component once per session with a transient installer after OS boot, before publication and ordinary MMS clients. A single-entry manifest supplies selector 16 on cpmsim and page 64 on RC. These are lab resources outside the extended 8 MiB backing at selectors 256 and above. No firmware RAM disk is borrowed. The trial consumes the manifest entry, checks that a second claim fails and binds the image to the same selector used at assembly. It neither discovers spare RAM nor patches an arbitrary run-time selector. This is a private platform reservation, independent of ALLOC.

NOSLOT runs a truncated copy of the initializer through its early failure path with an empty manifest. It returns carry before switching and discovery reports unavailable. This separate negative guest does not exercise failure handling by the success-only installer or persistence across reloads. A production initializer must check the return, keep the gateway unpublished on failure and maintain ownership across warm boots.

The successful installer keeps the 412-byte FDF image at 0200h in the original mapping (3 or 60). It fills 039Ch–1FFFh with A5h on disposable media only. AUDIT checks all 7,268 bytes after WIDE. The check detects lasting changes, not reads or writes later restored. Prior studies observed RC boot use of part of this range. Never apply this fill during firmware boot. No independent live FDF or XSUB workload was run.

The new mapping contains the 100-byte prefix area, 163 bytes of initial state, cpmsim helper at 15B8h, working tables and buffers, plus the body at 20A3h. Moving the body by 1C00h preserves page offsets. The installer skips gaps. The old generator's bank count now describes only state plus helper. The report measures the body separately. The existing 768-byte switcher, 510-byte XSUB placement and ordinary call path remain. The installer and audit use temporary application space.

## Evidence and limits

Eight final boots cover both profiles with synthetic interrupts and with delivery off. Each checks the 15 services through four RSX configurations, invalid layouts, mapped release, TICK forwarding, two BIG passes and 1,748,576 bytes of comparisons including overlap and wide counts. In every arm, 27 bulk elapsed, pending and mask measurements and four mixed totals match the corresponding original variant. Some individual RC interrupt acknowledgment delays changed. For B the largest sampled mask was 3,676 or 3,245 T-states and maximum delay 3,720 or 282. The three previously observed cpmsim snapshot differences remain. RC had none. These are emulator observations with the parent synthetic handler.

Preliminary runs first held addresses fixed in the new mapping, then raised the body and added the empty-slot control. The final checker compares elapsed times separately from acknowledgment phase. Event digests remain available for inspection. A stock 512 KiB system, physical interrupt behavior, arbitrary slot selection, failure after a partial copy, storage coexistence and cold or warm restart ownership are unqualified. The next test should inventory real platform grants and charge the reservation against the same finite RAM as application data, with a no-grant fallback to the shared layout.

## Reproduce

Follow the [wide-count setup](../mmscounts/README.md) and [bulk study](../mmsbulkio/README.md). Use fresh prefixes, assertions enabled and disposable media. From tools/studies run

```sh
VARIANT=fast LOGS=$SAFE/r3 bash mmsrelocate/run.sh r3
LOGS=$SAFE/r3 python3 mmsrelocate/report.py r3 full
VARIANT=cache LOGS=$SAFE/r4 bash mmsrelocate/run.sh r4
LOGS=$SAFE/r4 python3 mmsrelocate/report.py r4 cache
```

Each checker must end in PASS. The parallel launcher alone does not certify success.
