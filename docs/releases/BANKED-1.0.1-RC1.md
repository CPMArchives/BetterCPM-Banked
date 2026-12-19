# BetterCP/M Banked 1.0.1 RC1 • 19 December 2026

Ready for operator review on macOS cpmsim. Publication pending approval.

- BetterCPM-Banked-1.0.1-RC1.zip, SHA-256 `c884e07514bf7d34c9b935d001dffe50b2db894da78ca6db56d45b6d76e77585`
- Local source commit `30b660b92656a7ff8a00b13a1cea146d36210e42`, tree `3c2bd555f99b1c127ffbe05e7f332a72696a2ada`.
- GitHub 2.0 at `8d94d476` (#814). Offline base `c9023efd` combines recovered d1bfea82 and the two #813 roadmap changes. Verified #814's 19 file patches in reverse against the base. For integration apply only the qualification and receipt commits onto the live branch. Do not merge synthetic history.
- Inputs are the four pinned Banked 1.0 and Standard 1.4.1 ZIPs in RELEASE.json. Independent suite checkout 247887d4. Binary and payload digests accompany the [audit](../engineering/BANKED-1.0.1-AUDIT.md).

After extraction all 2,667 checksums passed before and after testing. Start.command built the simulator. Two default launches ran STAT MEM and BIG and halted normally. All eight profiles (BASIC and ANSI × ABI1 and ABI2 × 8000h and C000h) passed 102 steps each, including a 63,488-byte COM, plus the BIOS guard, media and recovery runs. Every profile carried 47 of 48 Standard command names, the matching overlays and HELP. SYSGEN stays offline.

The five JSON reports in source/docs/engineering/evidence/banked-1.0.1 reproduced byte for byte. The independent comparison covers 239 safe passes and nine controlled BIOS passes per split on BASIC ABI2 CCS fixtures, with the six existing BIOS differences and no new failures. Full ledger and physical terminal testing remain open. The compiler warned of an unused fn in simio.c while building the disposable observer.
