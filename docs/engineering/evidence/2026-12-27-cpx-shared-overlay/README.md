# Multiple CPX packages without an extra bank

27 December 2026 · BetterCP/M Banked 1.3 feasibility study

**A replaceable CCP can run a dynamically selected chain in space borrowed from the idle application.** Keep membership in private memory, run the packages together while the prompt owns the machine, and relinquish their entire execution area to a transient. This works on the stock three-application-bank RomWBW emulator with its RAM disk intact. The demonstration depends on being able to read package files again after a transient.

## Measured capacity

| Profile | Borrowed region | Space for package images | Largest extra image tested with RCP |
|---|---|---:|---:|
| cpmsim 63K, plain and MMS | 9000h–EFFFh | 21,504 B | 13,056 B |
| RomWBW 63K, plain and MMS | 8000h–BFFFh | 13,312 B | 4,864 B |
| Both 62K fallbacks | 8000h–EFFFh | 25,600 B | 17,152 B |

These are tested choices of window, not physical maxima. RomWBW 63K maps different upper pages for applications and the system. Its 16 KiB shared window is the tightest. The others stop conservatively at F000h. The area includes 1,536 bytes for the manager (909 bytes uncached, 951 cached) and 1,536 bytes of reusable carrier header workspace. The only persistent trial allocation outside the existing CCP slot is a 256-byte private page at 4F00h, including the bootstrap, FCB and eight eight-byte name slots. The table has a count byte and the cached build uses a validity byte. Image costs round up to 256 bytes, including each package's own descriptor. Reloading packs the chain consecutively, so removal leaves no external fragmentation after reconstruction. No stable image addresses are promised.

The reference RCP image is 8,213 bytes, occupying 8,448 bytes. It is one workload. A second image called PEAK consumed the entire remainder. Another run loaded RCP, 1,024-byte BRAV, 2,048-byte TELL and a variable FULL image that consumed the balance. Separate tests exercised eight one-page packages at once. Eight is a fixture limit. The synthetic handlers compare their own command and check their final allocated byte. Padding tests placement, not the complexity of similarly sized useful software.

## How the prototype works

The two independently installed BCP1 variants use the existing 8,704-byte slot. The uncached one reads a shell-local chain head. The cached one intercepts the existing warm CPX initialization call to clear validity before resuming it. The harness verifies the CRC and compares every byte outside the slot before adding test files. The rest of the OS is retained. This tests replacing the CCP on disk before boot. It neither hot-swaps the running shell nor qualifies arbitrary third-party CCPs.

ENABLE.COM installs a matched private bootstrap after PROMPT. XL name adds, XU name removes and XL lists names with free 256-byte pages in hexadecimal. These are experimental verbs. The guest reads real BCPX v1 files, verifies the trial format and code sum, relocates the images, builds a linked list and runs the handlers. The active table changes only after successful admission. Removing a name invalidates the old placement. A missing file on normal dispatch produces a warning and skips that item. The next reconstruction can recover it. The table persists across program return. Data changed inside disposable images does not.

The two policies have the same capacity. The uncached build reads all images on each visit. The cached one keeps them between consecutive handled calls and clears validity on management, a miss or CCP reentry. Commands beginning with X force a reload in this prototype. For RCP plus BRAV and TELL the cold path reads 12 manager records, 77 for RCP, 12 for BRAV and 20 for TELL. That is 121 logical 128-byte reads (15,488 bytes), excluding directory traffic and the command's own I/O. A cache hit bypasses those reads. The [new] and [hit] markers distinguish paths. Host timings include terminal delays and concurrent simulators, so they are unsuitable for hardware performance claims.

## Test coverage

The main matrix compares the two policies on six integration builds and on copies of three cpmsim factory images. Additional cache stress cases use the six integration profiles. Original image hashes correspond to the shared controls of [PR #82](https://github.com/CPMArchives/BetterCPM-Banked/pull/82). Integration images include staged work and are not a clean build of main. No production image was modified.

- Load multiple modules, execute each, fill the window, reject an extra page, remove a middle entry and reuse its space. Reject a duplicate, missing file, bad signature, bad code sum and a ninth entry. Distinguish the RCP version from explicit transient overrides. Read a two-record file and list its directory entry.
- Run BIG with the window full. Verify 64,512 bytes through FCFFh or the 63,488-byte fallback. Reject an oversized program, check RSX LIST with NDR, and repeat package execution. Observe fresh reconstruction after BIG followed by a cache hit. Exercise removing RCP while other handlers remain.
- In separate stress runs take PEAK offline by renaming its file on disposable media. Verify RCP continues, restore the file, invoke PEAK again, then unload it and run BIG with RCP alone.
- Standard RomWBW runs leave MD0 alone. The optional active MMS scenario explicitly initializes and relinquishes an empty emulated MD0 for MMS, independently of CPX. Both MMS cases retain the baseline 8,704 pinned bytes. Fixed code is 512 bytes on cpmsim and 506 on RomWBW. Main runs sweep 121,984 and 244,736 bytes respectively and recover 122,240 and 244,992 free. No CPX reservation is taken from MMS.

Early trials rounded a 65-record RCP read up to 66 and collided with the built-in ECHO verb. The final probe rounds reads to 128 bytes independently of allocation, uses BRAV, and checks the correct replacement CCP marker for each variant.

## Scope of evidence

This is an implementation experiment. It supports further work on cached reconstruction under EDR-0325 and EDR-0436. The small table omits most EDR-0334 identity, location and configuration fields. It uses drive A in the current user area and tests A0 only. Media changes can alter what is reloaded. A production design needs stable source selection, validation, error recovery and an explicit policy for persistent state. The bootstrap and manager assume trusted matched files. They do not implement all carrier checks or init and shutdown callbacks. Commands and constants are specific to the measured images.

Before release, audit private page ownership and cache invalidation across other TPA users, DMA, nested shells, cancellation, GET/SAVE/POKE and shell transitions. Verify optional and required package behavior, startup selection, explicit lifecycle hooks, media loss and all compatibility paths. The full EDR-0257 procedure, including isolated destructive file tests with matching transient commands hidden, remains open. No physical hardware or independent assurance is claimed.

## Reproduction

The files here document a lab fixture, not a standalone build. Use only isolated copies with the matching integration links, host tools, paired module builder, RCP carrier, factory media and emulators from the placement study. Under the original fixture, place these sources in shared and run python3 -B shared/probe.py with the hyphen-separated case fields as separate arguments. Assertions must be enabled. The stress flag selects the additional media cases. The held flag selects disposable factory copies. Never run the helpers on working disks.

The replay verifier consumes the local run directories, logs and the earlier evidence/results.csv. It checks ordered guest output independently of the live prompt matcher. The CSV records input, replacement CCP, manager image and raw terminal hashes. Terminal captures and emulator images are retained locally. Zero in the fixed MMS column means inactive.
