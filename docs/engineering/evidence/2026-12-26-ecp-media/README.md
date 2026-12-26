# ECP recovery when the native shell helper fails verification

[Guest evidence](results.txt) · [Candidate decision](../../decisions/pending/2026-12-26-ecp-media-recovery.md) · [Earlier automatic recovery](../2026-12-26-ecp-auto/README.md)

A repaired disk could revive a shell command after the prompt had returned. Both cpmsim controls reproduced this on the earlier hybrid integration. The operator ran VER /V after repair. The display then showed Push 2 and the old shell's RUNMAX and PING. The command had been published before the helper failure. The evidence does not demonstrate replay of the entire typed queue.

## Results

| Emulator | Depth | Fixed MMS | TPA | Both fault points | Three post-repair chains |
|---|---:|---:|---:|---|---|
| cpmsim | 3 | 512 bytes | 63K | Pass | Pass |
| cpmsim | 4 | 512 bytes | 63K | Pass | Pass |
| RC2014 RomWBW | 3 | 506 bytes | 63K | Pass | Pass |
| RC2014 RomWBW | 4 | 506 bytes | 63K | Pass | Pass |

Across the four corrected boots the guests verified 42 nested returns, 16 maximum COM runs through FCFFh and 20 MMS reports. A clean rebuild matched both platforms' images and the guest binaries. The repeated cpmsim transcripts matched, and the original automatic recovery cases also passed on the rebuilt cpmsim images. No hardware or release qualification is implied.

## Two failure points

The driver changes one checksum byte in a disposable boot image, keeps the helper invalid through the next prompt, restores all 512 bytes and compares them with the original. The data remain readable. These injections exercise failed verification rather than a device timeout.

1. Pause a shell and damage the helper. VER /V must report SH IO and never print the TPA report. The failed launch takes the warm path. Input encounters the same fault again. After repair, WAKE must refuse the old pause. An independent PING gets a fresh allowance.
2. Run `jnest;waitio;ping;echo STRAY`. The first frame publishes the next shell and WAITIO blocks for a character. Damage the helper while the shell and pending text coexist. Release WAITIO. Require SH IO and an editor prompt. Restore the disk and run VER /V. No second frame, resolver, trailing echo or shell return may appear. Unload must succeed.

The same boot then reloads the service and exercises normal nesting, two typed siblings and replacement by a submitted chain with insufficient credit. The verifier checks the ordering, saved frame contents through the guest assertions, remaining allowance on each return, refusal of generated PING in the exhausted chain, and a maximum COM outside the shell.

## Implementation

The [native recovery correction](https://github.com/CPMArchives/BetterCPM-Banked/commit/a2c1f93fc48adc7b3fb37918d25c7e7b33945dfb) comes from the concurrent PR #66 assurance work. The reader, overlay and linker inputs matched the published source byte for byte. It adds the fault latch, refuses unverified launches and clears interrupted shell work on a successful lookup. It is a fixture dependency. The main source checkout is unchanged.

The hybrid adapter also calls CCP_VCANCEL on failed input selection, clears the parked origin and initializes editor accounting. Failed launch restores the lookup context, zeros the parked origin and resolver state and cancels the queue before warm return. The 19-byte handler occupies Bank 0 at 16E2h. Moving 23 bytes of accounting code into the console tail leaves 505 of 510 payload bytes in use in the checked overlay. The reader stays at 72 bytes. The manager remains 2,048 bytes. The early MMS entry, fixed slot and common component are compared with their hybrid baseline hashes.

## Reproduction

Use the base and ECP_PLATFORM from the [earlier study](../2026-12-26-ecp-auto/README.md). Keep its completed run directory for the cpmsim controls. Use [PR #66 at a2c1f93f](https://github.com/CPMArchives/BetterCPM-Banked/tree/a2c1f93fc48adc7b3fb37918d25c7e7b33945dfb) as the native checkout. Pass that copy as the second argument to `bash run.sh "$base" "$native" "$prior"`. Run with Python assertions enabled. The driver prints a fresh work directory. Only the emulator copies there undergo checksum changes. Both depths use the same prior application contracts, with 26 client bytes for three levels and 17 for the experimental four-level variant.
