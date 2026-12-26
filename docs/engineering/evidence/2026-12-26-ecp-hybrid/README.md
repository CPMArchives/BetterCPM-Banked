# Hybrid script accounting with Phase F MMS

[Guest transcripts](results.txt) · [Accounting candidate](../../decisions/pending/2026-12-26-ecp-hybrid.md) · [Placement candidate](../../decisions/pending/2026-12-26-ecp-phase-f-layout.md)

Both emulated 63K systems ran the hybrid guard with active Phase F MMS. Control and experimental builds used Banked 4dec2c0a. The memory maps and the common, fixed MMS and early-entry components matched on each platform. Each platform also ran a separate cancellation audit and a missing-initializer disk. No release image was edited.

| Measurement | cpmsim | RomWBW RC2014 |
|---|---:|---:|
| Maximum COM tested, bytes | 64,512 | 64,512 |
| Fixed MMS code in 512-byte slot | 512 | 506 |
| MMS managed bytes | 131,072 | 253,952 |
| Free before and after the public probe | 122,240 | 244,992 |
| Free during allocation | 19,200 | 141,952 |

The Phase F public client requested 102,401 bytes, charged 102,528 and reserved another 256. The production report decoder checked ownership and recovery before and after the command sequence. These allocations were released inside each probe. No cross-command survival of a foreground allocation is claimed. RomWBW began with MMS inactive, refused initialization while MD0 was assigned and activated after unassignment on private emulator media.

## Admission rule

The explicit post-close service charges once and sets the expected count to FFh. The next nonempty queue consumes that credit. Otherwise a count unlike the expected remainder costs a launch. An accepted observation records RC minus one. That result cannot be FFh for a nonempty byte count. Editor and typed-sibling acquisition clear the credit and reset depth and allowance. The four-unit and two-level settings are deliberately small test parameters.

| Case | Result on both platforms |
|---|---|
| Five typed PINGs | Each has three units left immediately after fallback admission |
| SUBMIT TWO followed by pending PING | D2 then D1 in the script, then 43 for a fresh typed sibling |
| SUBMIT MIX calls LEGACY TWO | E1 then E0, two levels and exactly two launch charges |
| LEGACY REV calls SUBMIT TWO | Same result in the other direction |
| SUBMIT R1 replaces queues with matching counts | Cooperating writer refuses third launch and cancels parked ECHO AFTER |
| LEGACY L1 makes consecutive one-record queues | Observer refuses third launch and cancels parked ECHO AFTER |
| SUBMIT SAME replaces one remaining record with LEGACY R3 | D2 shows a missed legacy launch at apparent level one |
| Missing MMSINIT or MRECOVER | One diagnostic, unavailable probe, working batch and full-size COM |

In the hex probes the high two bits indicate source, the next two indicate depth and the low four show units left. LEGACY is the disk SUBMIT renamed. It is not a separately sourced DRI binary. A matching unannounced replacement remains indistinguishable by count. The earlier finite-work argument applies within one uninterrupted ownership interval, with the prepaid observation adding at most one count reset per successful explicit admission. A marker does not prove writer identity.

## Fit and limits

The context takes 188 of 192 bytes at 4840h, including four data bytes. The observer occupies 1BA8h–1BFFh immediately after the path bridge's padding. The console continuation uses 16 more private bytes. The trial preserves the 3CF8h startup guard and the 127-byte effective line. It removes an unused maximum-length byte from the private CCP declaration and checks the linked addresses. A 127-byte rewrite and a maximum COM returned successfully. The separate audit checks duplicate replies, single expansion, cancellation after reply publication and normal subsequent execution.

The XONE hook from the preceding study shares space with the startup guard. Three exploratory layouts failed at boot or command acquisition. See the placement candidate. The passing profiles use the default CCP without XONE. This study does not qualify simultaneous nested shells, file associations, task switching, physical hardware, a dual-layout release image or the full public resolver interface.

## Reproduction

Use the completed explicit directory from the [ownership comparison](https://github.com/CPMArchives/BetterCPM-Banked/tree/0cc4893366d3d967e1d0b33390bc23723de7324d/docs/engineering/evidence/2026-12-26-ecp-ownership) including its refusal follow-up. Keep ECP_PLATFORM set. Run bash run.sh with the absolute explicit directory path from a checkout containing 4dec2c0a. The script prints a fresh lab path. The main and control profiles are individually linked with MMS enabled. The inherited source edits are confined to the ECP fixture files, whose underlying unmodified sources match between 484e9f8f and 4dec2c0a. The final wrapper groups the separately exercised build and test steps. The original campaign used concurrent disposable images and a shorter cpmsim boot timeout.
