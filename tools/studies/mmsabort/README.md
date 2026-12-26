# Q7.7 · Recover an abandoned mapping at owner exit

Isolated Banked 1.1 Z80 study using [G32 separate serial arrays](../mmsfast/README.md). See [run evidence](RESULTS.md). No production hook is installed.

## What becomes automatic

A fixture represents two ways the OS can regain control while page zero is hidden. A high callback returns to a termination wrapper without UNMAP. A second client discards its stack by setting SP to 0008h and jumps to an exit stub. The first simulates an owner ending on callback return. Ordinary callback completion inside a continuing application must use UNMAP alone. Neither client has to call FREEALL.

The stub loads the expected departing owner into B and the banked RECOVER address into HL, then jumps through the existing six-byte gate at FFEFh or FD8Ch. Its DI and bank selection make the storage service visible before any stack access. RC also selects the second system page. RECOVER replaces SP, requires ACTIVE = 1, compares the saved owner with B and validates its range. It ignores the changed client packet. It reinstalls the clean transfer overlay because MAP patched the live copy. It runs FREEALL while serialized, clears ACTIVE on success and tail-calls RESTORE with a synthetic destination. RESTORE reinstates the 128 saved bytes and the application pages. The test landing at 0103h checks the result and eventually uses normal BDOS and warm boot.

A preliminary variant restored the caller first and relied on the low client to finish FREEALL. Both platforms passed, but that left cleanup dependent on the client. The final version completes cleanup inside the bank before releasing the mapping lock. This order assumes no reentry, no outstanding raw access and no interrupt during the transition. The gateway has already displaced the mapped payload before reclamation. FREEALL is not transactional. A failure after partial reclamation requires a trusted fallback.

| Cost in bytes | cpmsim EXX | RC2014 RomWBW |
|---|---:|---:|
| Fixed kernel including scratch | 512 | 492 + 7 |
| Added common gateway | 0 | 0 |
| New banked instructions | 51 | 55 |
| Service image including padding | 1,914 | 1,876 |
| Remaining through 0FFFh | 134 | 172 |

On cpmsim the new code consumes existing padding. Only two bytes remain before the fixed 0F40h transfer helper. The 134 bytes above are at the end of the image. The existing 768-byte switcher, separate serial arrays, tables, shadow and transient client are outside the fixed kernel count. XSUB remains displaced.

## Checks and limits

Each client writes through MAP, releases normally, remaps and reads back the change. It then overwrites the public owner with 2 and requires wrong-owner UNMAP and locked FREEALL to fail. The damaged-stack case also presents 2 as the exit owner. The mismatch branch at C006h emits marker 239 only for this deliberate fault and retries with the correct identity. Other failures stop in the fixture. This interception tests detection, not a real reset. Marker 240 precedes exit, 241 indicates arrival in the restored low page and 242 follows the full workspace comparison.

The two departed handles must fail QUERY, the surviving owner's 128 bytes must all equal 73, and the stack sentinel and common-memory guards must survive. The final client frees the survivor and allocates, queries and frees all 8 MiB. This checks capacity reclamation, not every byte of payload. The sequence repeats after COLD and reinstallation, including a full-size COM, CONFIG and mounted disk operations.

The wrapper at C000h, stack top B000h, identity and landing address are supplied by the test program. No production reservation for those addresses is assumed. A 63 KiB COM proves transient capacity independently of the fixture. An arbitrary program could overwrite these addresses. A production design needs an always-reachable entry, OS identity, scratch stack and trusted continuation, plus a cold path for inconsistent state. No arbitrary JP 0, CALL 5, hang, NMI, interrupted MAP or corrupted metadata recovery was demonstrated. Direct writes are not rolled back.

## Reproduce

Use the expanded instruments, fixtures and environment in the parent G32 study with assertions enabled. From a clean disposable copy of tools/studies run each once.

~~~bash
bash mmsabort/test.sh cp
bash mmsabort/test.sh rc
~~~

The scripts generate the planes profile, add the recovery and client sources, assemble them and boot scratch disks. The monitor trace and listings remain under abort-cp/cp and abort-rc/rc. RomWBW uses the hash-checked RCZ80_std.rom. The expansion is simulated. Physical hardware and stock capacity remain unqualified.
