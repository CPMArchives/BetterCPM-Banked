# PR #98 · LIST recovery and device drivers

29 December 2026 · Developer return to Engineering Assurance

**Request independent requalification. Keep merge and publication on hold.** This report accompanies the candidate it describes. Pin the commit containing this file when repeating the tests. No ABI approval or general risk acceptance is implied.

## What changed

The previous correction at 3e6a1a5f707a715a89cc042b6651b49256e12431 could interpret ordinary queued R and S as Retry and Skip. The earlier zero-byte result therefore did not establish a deliberate decision. A raw question now gives firmware 256 bounded polling passes to deliver input into the eight-byte queue before the guest displays the choices. The managed protocol, provider ownership, SIO status check and error acknowledgment are unchanged. The prompt is shorter to fit the existing slot.

The owner retained **automatic Skip at eight saved keys**, accepting that intended printer output can be lost. The guest announces LIST skipped, leaves the eight bytes for the caller and stops reading. In the test they spell copy.txt. The next byte is the equals sign, followed by multi.txt. PIP completes the copy. This exercises a ninth key following saturation. It cannot guarantee lossless transport when a terminal continues sending into a full UART. A raw key arriving after the input check can still act as an intervention. Managed mode is the option for unambiguous framing.

## Developer disposition

PASS applies to the named emulator fixture. UNTESTED marks the platform without the RomWBW SIO path. Independent disposition remains open.

| Finding | Profile | Result | Evidence |
|---|---|---|---|
| EA-98-04 | RomWBW 62K | PASS | [Burst](faults/62-burst.txt), [CTCH](faults/62-burst-ctc.txt), [stall](faults/62-stall.txt) |
| EA-98-04 | RomWBW 63K | PASS | [Burst](faults/mms-burst.txt), [CTCH](faults/mms-burst-ctc.txt), [stall](faults/mms-stall.txt) |
| EA-98-04 | cpmsim 62K | UNTESTED | No SIO interrupt path |
| EA-98-04 | cpmsim 63K | UNTESTED | No SIO interrupt path |
| EA-98-01 | cpmsim 62K | PASS | [Ownership](coexistence/cpmsim-62-pending.txt), [queue](faults/cpmsim-62-queue.txt) |
| EA-98-01 | cpmsim 63K | PASS | [Ownership](coexistence/cpmsim-mms-pending.txt), [queue](faults/cpmsim-mms-queue.txt) |
| EA-98-01 | RomWBW 62K | PASS | [Ownership](coexistence/romwbw-62-pending.txt), [queue](faults/romwbw-62-queue.txt) |
| EA-98-01 | RomWBW 63K | PASS | [Ownership](coexistence/romwbw-mms-pending.txt), [queue](faults/romwbw-mms-queue.txt) |
| EA-98-02 | cpmsim 62K | PASS | [Managed input](coexistence/cpmsim-62-recovery.txt) |
| EA-98-02 | cpmsim 63K | PASS | [Managed input](coexistence/cpmsim-mms-recovery.txt) |
| EA-98-02 | RomWBW 62K | PASS | [Concurrent](faults/62-recovery.txt), [single](faults/62-single.txt) |
| EA-98-02 | RomWBW 63K | PASS | [Concurrent](faults/mms-recovery.txt), [single](faults/mms-single.txt) |
| EA-98-03 | cpmsim 62K | PASS | [Printer and AUX control](providers/cpmsim-62-port.txt) |
| EA-98-03 | cpmsim 63K | PASS | [Printer and AUX control](providers/cpmsim-mms-port.txt) |
| EA-98-03 | RomWBW 62K | PASS | [ACIA refusal](faults/62-wrong.txt), [SIO](providers/romwbw-62-sio.txt) |
| EA-98-03 | RomWBW 63K | PASS | [ACIA refusal](faults/mms-wrong.txt), [SIO](providers/romwbw-mms-sio.txt) |

## Findings to reproduce

1. **EA-98-04.** With no OS disk the [ROM selector](faults/firmware.txt) emitted 249 BAD INT @054B messages in six seconds on this run. The count depends on host throughput. The original EA observation was 14,641 in 25 seconds. The guest tests held the first blocked poll, offered RS and Ctrl-C before the question, then released the CPU. The third byte overran. Reset cleared mask 04h from 06h, leaving 02h. No Z was accepted while stalled. A fresh R after readiness returned delivered Z once. PIP saw RS and copied the file correctly. A separate post-bind status mismatch blocked transmission despite TX ready, then Retry produced a second Z. The complete B trace was 80h from firmware, Aa from the BIOS and BDOS checks, then ZZ from those two distinct requests. See the [wire trace](faults/62-accept-wire.txt). Deliberate Skip before acceptance must deliver zero. Do not infer intent from a zero count alone.
2. **EA-98-01.** An already readable S survives two questions and returns to the caller. Refusal and sustained busy allow lowercase Retry and Skip. Two busy intervals made 16 attempts with no accepted byte. Delayed completion and permanent pending preserve ownership. Binding and unload refusal protect the outstanding transfer. Suppression lasts until resume or return to the CCP. Direct Ctrl-] then S works with the separate operator endpoint unavailable. This still needs a working console. A severed serial line cannot carry an intervention.
3. **EA-98-02.** The fixture delivered 200 ordered bytes with 214 wire receipts and 200 credits. Retry and Skip remained reachable with eight outstanding bytes and 192 host-held bytes. Quoted 1Dh survived. There was no detected ACIA overrun. The earlier 3Ah to 3Bh substitution at byte 128 remains unexplained. The adapter from 2768b4b7 rejected 1Eh 2Eh. Upgrade the adapter before enabling managed mode. There is no negotiation. Only 1Eh 2Bh returns a credit.
4. **EA-98-03.** Both wrong-media tests refused SIOB and DVR B. The private query found no bound provider before or after and IOBYTE stayed 41h. VER /V worked. On SIO, A remained the console. Refusing A preserved B. The expected new B bytes were AaABCDEFGHIJKLMNOP. DVR X selected the screen. The cpmsim controls produced Aa on the printer and AaABCDEFGHIJKLMNOP on private AUX. The signature is specific to these emulator profiles. Keep media separate and reserve channel 3 and the shared CTC vector before running CTCH.

## Scope and repeatability

The direct build used private merge tree f3cac102abc5d85036068c29308ad97c98a7cf46 with the driver changes over main f4a66c59be1e3c811e97d641c0565509961434fb. The common ancestor was e18bb1902c243f3b94483d509bf83ce69d16191f. The staged build used 6aebccdbff82759a68ac6fe455a910ff11349d4c. All four system disks, six provider images and four manifests matched across both paths. A source comment changed the menu source digest, so both paths were rebuilt and compared again. See [final hashes](build.sha256) and [ordinary controls](control.sha256). The ordinary plain and MMS images matched the corresponding main builds.

The 20 coexistence and eight provider boots used private disk copies and disposable blank MD0. Only the opt-in BASIC target was tested. Maximum COM remained 63,488 bytes through F8FFh and 64,512 through FCFFh. MMS used 512 bytes on cpmsim and 506 on RomWBW in 512-byte slots. Free MMS readings were 122,240 and 244,992 bytes respectively. The core runs cover original DRI programs, disk comparisons, GET twice, PEEK, protected and oversized loads, warm returns, seven successful admissions and an eighth refusal with the seventh service still working. Monitor and CPX component comparisons and [overlay checks](layout.txt) supplement those functional checks. They do not prove every possible memory boundary or CPX recovery path.

The optional shell reader retains 11B8h–11FFh. The menu uses 4B80h. No combined shell build was qualified. ECP reply storage at 4B80h and association decoding at 1798h conflict with this experimental map. Do not deploy that combination. [CTC traces](ctc) cover the 78h handler, timer RETI paths, reset, I, IM1, IFF1 and stack samples. Hardware remains untested.

Use the [build instructions](../RECOVERY.md) and [diagnostic procedure](README.md). The recovered EmulatorKit lab was used with the stock ROM hash recorded in the logs. A clean checkout of the prescribed EmulatorKit revision b145b9003d94af73f92cca7f73c0ab1c6be6951d was unavailable. Early runs on a heavily loaded host expired during boot. Extended host deadlines left the guest budgets unchanged. An initial test launcher misrouted pending jobs and attempted duplicate log creation. Failed launcher attempts were excluded. Only completed transcripts counted. See [first failures](baseline) and [intermediate traces](diagnosis).

A separate end-to-end run of `PRIVATE_DRIVER_AUX=1 bash study/device-io/recovery.sh` passed in a disposable checkout of the staged study files. The permanent-busy fixture and its stricter queue assertion were added while that run was active. All four extended queue runs passed separately on the same images. The saved evidence checker below requires the extended results. Seven decision-register tests passed and one was skipped. DNS blocked the direct online check. The candidate validator ran against 1,122 central IDs retrieved through GitHub.

Run from the project root.

```sh
python3 -B study/device-io/check_recovery.py
python3 -B study/device-io/check_recovery.py study/device-io/intervention
python3 -B study/device-io/intervention/ctc/check.py
```

The [unnumbered decision candidate](../../../docs/engineering/decisions/pending/2026-12-29-banked-list-input-ownership.md) accompanies this work for central consolidation. The owner decision concerns full-queue behavior only.
