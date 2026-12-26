# Function 180 · Isolated MMS discovery

26 December 2026 · [Measurements](results.txt) · [Option C baseline](../mmspack/README.md)

## The two contracts

The [shared dispatcher](../../../src/bdos/dispatch.mac) returns a pointer to a [BV version-1 table](../../../src/bdos/versions.inc). [The existing test](../../test_bdos.py) compares the header including a count of three. Adding a fourth entry changes that contract. No shared descriptor or generator was edited.

The tested 63 KiB Banked 1.1 public path in [public-bdos.mac](../../../src/banked/public-bdos.mac) handles 181 separately and routes 180 through the unsupported fallback. With the tested inputs A, B and HL return zero and DE survives. [Banked VER](../../../src/banked/ver.mac) prints generated text. Its output is a regression control, not evidence of descriptor parsing.

## Private convention

Call 0005h with C=180 decimal and DE=4D53h. A successful prototype reply is HL=4D4Dh with D=major and E=minor. [The same client](detect.mac) on both platforms requires the signature, then checks the major. The trial value 1.0 identifies the test API, not the OS release or a separately maintained implementation revision. No final codes are assigned. A and B are not version fields. No caller memory is dereferenced for discovery. The implementation advertises the private service after BOOT, INFO and installation checks. Public service dispatch itself remains unfinished.

The key is deliberately a compatibility exception. An old caller using this exact register combination receives a new result. Other systems may interpret 180 differently, including treating DE as a pointer. Neither the key nor an arbitrary 16-bit reply is proof that an unknown OS is safe to probe. Limit use to identified, qualified Banked systems pending a broader discovery policy. Do not query through a displaced page-zero vector.

## Builds and controls

* dis2 adds a 24-byte selector where five fallback bytes and 19 spare bytes fit at 13E8h–13FFh. This costs 19 extra BDOS bytes outside the fixed slot.
* dis4 keeps the selector inside the fixed slot. The [generator](strict.py) removes the private kernel's last-match hint, retaining ordinary search from the first record. The integrated backing allocation has one record. This saves 25 bytes, used for 24 bytes of code and one padding byte. A three-byte JP replaces the start of the existing fallback in RAM. Nonmatching requests still take the original fallback. No growth in the 768-byte switcher or Option C service image. This change should be reconsidered for a kernel with many backing records.
* Both publishers execute from a temporary common-memory copy in the installer under DI. The disk BDOS tail remains unchanged. A cold reload clears the hook. A production build needs an explicit lifecycle, atomic publication discipline, integrity checks and withdrawal on invalidation. No recovery from a partially written jump is claimed.
* dis3 restores the factory boot region on disposable media with the test clients added. It tests the original Banked result and three emulated replies. A simulated legacy pointer D123h must not be accepted. A 1.7 reply is distinguished from an unsupported 2.0 reply. This is not a run of Standard, CP/M 2.2 or CP/M 3.
* dis5 uses the dis4 kernel and installer. [ALL180](all.mac) iterates DE=0000h–FFFFh with B=A5h and initial HL=CCDDh, before and after installation. For all unclaimed values it checks A, B, HL and DE. The claimed case checks HL and DE. Flags, undocumented register state and timing are outside this comparison.

## Integration checks

Each integrated trial checks before publication, after publication, after ordinary program returns and controlled exits, immediately after cold reload, after reinstallation and after the second workload. The [register client](query.mac) captures A, B, HL and DE for 12, several 180 inputs, 183, 181 and 25. The report removes only validated framed measurements before applying the inherited integration checks. VER /V output is compared to the factory control for each platform. The suite includes all 15 private services, XSUB, format and disk checks, two boot cycles and four BIG checks. The first exploratory call to Q5CHECK lacked its MMSMIX and MMSDRAIN prerequisites and failed. Its publisher also appeared in other clients. Both issues were fixed before the reported trials.

The test harness assumes the exact lab images. It verifies the original tail bytes, the strict selector encoding, kernel lengths and stock ROM digest. The study does not modify production files, flash firmware or establish compatibility with an interposed RSX chain.

## Reproduction

Follow the [parent environment](../mmspack/README.md) through fdfbin. Run with assertions enabled from tools/studies using fresh prefixes.

```sh
set -e
for v in cp rc
do
  N=dis2 bash mms180/test.sh "$v" full
  N=dis3 bash mms180/test.sh "$v" extra
  N=dis4 bash mms180/test.sh "$v" strict
  N=dis5 SWEEP=1 bash mms180/test.sh "$v" strict
done
python3 mms180/report.py dis2 dis3 dis4 dis5
```

Selected build and guest log lines follow the report in results.txt.
