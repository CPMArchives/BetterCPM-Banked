# CCP-only reassessment after streaming and split binding

28–29 December 2026 · [Initial study](2026-12-28-ccp-only.md) · [Guest measurements](evidence/stream-and-bind.json) · [Decision candidate](decisions/pending/2026-12-28-stream-and-bind.md)

**The limiting service map now has room for the command package. Keep the current production placement.** Receiving the largest RSX group no longer needs a separate 3,712-byte buffer. The default command image can execute its binding and dispatch paths in Bank 2, retain the result across a full COM and reach a service again. Automatic entry still depends on the original Bank 0 command loop. No reusable Bank 0 allocation was demonstrated.

## Space on the three-owner core

These are conservative estimates from the [original physical ledger](https://github.com/CPMArchives/BetterCPM-Banked/blob/fb122c0684b8b8e2bce06ff9c4645ba5a90e8fff/docs/engineering/evidence/ccpbank/services.json). The comparison keeps the previous service-engine envelope. Its few unused bytes are excluded. Bank 2 headroom includes fragmented, unqualified gaps. The final column is a measurement of usable released storage.

| Guest | Original unassigned | With uniform slots and streaming | After CCP and local probe workspace | Bank 0 released |
|---|---:|---:|---:|---:|
| cpmsim 63K | 14,797 | 20,301 | 11,046 | 0 |
| cpmsim 63K MMS | 14,798 | 20,302 | 11,047 | 0 |
| cpmsim 62K | 10,701 | 16,205 | 6,950 | 0 |
| RomWBW 63K | 7,629 | 13,133 | 3,878 | 0 |
| RomWBW 63K MMS | 5,838 | 11,342 | **2,087** | 0 |
| RomWBW manual 6 | 10,701 | 16,205 | 6,950 | 0 |

Uniform slots save 1,792. Streaming removes the 3,712-byte inbox, with four new scratch bytes included below. Charge 8,704 bytes for the complete package at 3200h–53FFh and another 551 as follows.

| Address in Bank 2 | Bytes | Owner |
|---|---:|---|
| 2E00–2EAF | 176 | Command stack including low guard |
| 2EC0–2EFF | 64 | Rendered line reservation |
| 2F00–2F07 | 8 | Base, current head, startup and error flags, prospective head |
| 2F10–2F4F | 64 | Format |
| 2F80–2F83 | 4 | Records remaining in current carrier, member count and rolling CRC |
| 2FA0–2FA7 | 8 | Diagnostic extension descriptor |
| 5400–54E2 | 227 | Split binding worker |

The predecessor's −1,252 on RomWBW MMS included 178 of those 551 bytes. Removing the inbox and charging 373 more gives +2,087. No part of 5600h–5CFFh, 7400h–7FFFh, MD0, or a fourth owner backs this placement. The existing activation test uses MMS on disposable RomWBW media. The worker abuts the package. There are still only eight spare bytes within its format. Neither a bigger command image nor a production bridge is included.

## Streamed admission

The [receiver](../../tools/studies/ccponly/stream.inc) runs under the existing private sequential F0h contract. Bank 0 validates each 128-byte GET and supplies E in order. The first record triggers directory verification and resets local state. For a group, the header occupies the existing 512-byte IMAGE workspace at 2900h. The other 28 records go directly to the first 512 bytes of seven fresh 768-byte slots. A compact member consumes one record, an extended member four. An unwrapped extended carrier also needs one fresh slot. A replacement requires a new ordinal under the existing stale-gate policy.

Before each member the receiver bounds SERIAL plus the incoming ordinal to seven slots. It never selects active or retired pages. It checks header padding, tracks the received payload CRC and rejects partial or inconsistent groups. The existing validation and relocation path processes the staged pages in order. It uses IMAGE as scratch after the header check. The 1,851-byte rollback copy at 6A00h–713Ah protects the directory during this second pass. The original gate projection is published only after success. A failed GET leaves unpublished bytes in unused slots. A new stream resets parsing at E=0. This depends on the synchronous, non-interleaved interface. Asynchronous interruption during the commit itself remains unqualified.

The first implementation passed seven extended carriers but treated 128 from the compact length field as a continuation count. The corrected path sets that count to zero for compact input. All final results use the corrected receiver. The assembled engine occupies 2,044 bytes on plain and fallback builds and 2,043 on 63K MMS within its original 2,048-byte envelope. No extra on-disk service block is required.

## Binding and return

The [probe](../../tools/studies/ccponly/bind.py) first matches the original package byte for byte. Under DI a temporary common routine selects the system mapping and executes the directory validator from pds-directory.inc. It captures the twelve-byte descriptor and the computed history address. The service view receives the relocated command image, stack, test descriptor and command-side portions of PW_BIND, H_PATCH and MC_INSTALL. The worker patches offsets while the destinations are visible. The guest checks all 436 bytes of the installed multiple-command runtime against a separately assembled copy at its final address.

The instrumented entry uses the real variable initializer, skips startup files, runs CPX_INITIALIZE and stops before CCP_RESTART. CPX_DISPATCH handles PROMPT OK. A second input falls through to a diagnostic descriptor. Its bridge saves the command SP, switches to the application mapping, resolves AAAA through BDOS 182 and invokes the granted service. The return checks the counter, command SP and stack guard. The diagnostic exercises the existing application-to-system-to-service route. It does not qualify arbitrary reconstructed CPX pointers in the service mapping.

A maximum COM then occupies the entire advertised TPA. AGAIN.COM supplies a fresh diagnostic bridge and comparison bytes. It checks the retained OK setting and runtime, repeats dispatch and expects the next service counter. It supplies **no replacement command package, binding routine or MCL template**. The original host launches both diagnostics and regains control through JP 0.

The first bridge image at 9000h occupies 629 bytes on cpmsim or 639 on RomWBW including alignment, validator and tests. Its 436-byte template at 9600h, 14-byte handoff at 9800h, stack top at 9FF0h, staging copies at A000h and C200h and 436-byte oracle at C400h are temporary TPA uses. They are absent as permanent allocations. The experiment cannot reserve them while a transient owns the TPA. Calling time includes emulator and disk work, so no isolated production switch latency is inferred.

## Adoption gate

The original 1E00h–3FFFh area still hosts the actual command loop and overlapping cold storage. Gross 8,704 less retained 8,704 leaves zero bytes and a zero-length safe run. There are no permanent new stubs. The existing 512-byte cpmsim and 506-byte plus six padding RomWBW MMS images remain within their original limits.

A production move needs an automatic bootstrap and return path, stable cross-bank bindings for the real RCP and other CPXs, and ownership of every address involved in monitor, startup, prompt, DMA, error and interrupted returns. The diagnostic bridge cannot be counted as free resident code. The full loader, interrupt, offline recovery and provider suites have not been qualified for a relocated host. Preserve the original host until a checked allocation in the old window can survive those paths. The receiver is worth independent review. No merge, release or hardware change is proposed here.

## Test protocol and reproduction

All 36 cold guest runs passed, six profiles in each of six suites. The full Bank 0 CPX regression also covered the GET and POKE monitor paths, failed loads, initializer rollback, middle removal, maximum and oversized COM files and RCP reload. In the mixed tests all 30 whole-image comparisons passed. After binding, AGAIN returned the fourth counter value on every profile.

The six profiles include real MMS activation on both enabled guests, the cpmsim fallback disk and RomWBW manual selection 6. Each suite uses a fresh copy. The small, large and mixed cases exercise seven compact, seven extended or four compact plus three extended carriers. Each corrupts the last member with a resealed outer CRC before admitting the valid group, calls all seven twice across a maximum COM, lists NDR and refuses an eighth before and after retirement. Mixed also compares the original staged command package five times and runs BIND and AGAIN. These final two probes run after the seventh service has retired. The complete seven-slot test is separate from the bound command invocation.

The [transaction COM](../../tools/studies/ccponly/transactions.py) rejects wrong group CRC, padding, count, inner corruption, truncated and concatenated input. It exercises a source that ends at the TPA ceiling before all records are available. It then accepts a compact/extended group, refuses replacement while held, releases it, rejects a damaged replacement, checks the live counter, replaces successfully, rejects the old gate, confirms state transfer and exhausts all seven admissions including retired ordinals. The bounds test checks RET, JP 0, BDOS 0 and BIOS warm entry through FCFFh or F8FFh with RCP present. It runs a further 12,544 bytes on cpmsim or 4,352 on RomWBW and refuses 256 bytes more. These are tests using the ordinary Bank 0 host.

Base commit 5aa29397f7490dd6162d37ee270c0da90c637039 on the PR 118 study branch, with the same production sources as f4a66c59. Use an unused local output directory. KIT, LAB and OLD have the meanings in the [initial reproduction notes](2026-12-28-ccp-only.md). OLD points to the PR 116 checkout. Set R to an absolute log directory. Require Python assertions, z80asm and cpmtools.

During testing the synced build kit lost local access to its 360 KiB probe disk. We recreated that input in temporary storage from the existing 63,488-byte BIG.COM and the SDK disk definition using the bootstrap recipe in tools/build_banked_romwbw.py. We used the staged source tree for the enabled and plain builder calls with BCPM_SHELLS=1 and CCPDUMP set to the build directory. The 62K disk came from the first step of the same corrected build. Testing used the guest images directly, before distribution packaging. The emulator and ROM used for retries matched the original SHA-256 values. Reconstructing each mixed guest disk from the retained probe sources reproduced all six guest hashes.

```bash
set -eu
export PYTHONPATH=tools
unset HIGH ENTRY LOCAL BIND TXN KIND PYTHONOPTIMIZE
d=tools/studies/ccponly
mkdir -p "$R"/{bounds,regress}
python3 -B "$d/stream.py" "$KIT" "$R/build" "$LAB/RC2014/RCZ80_std.rom"
for k in small large; do
  KIND=$k bash "$d/run.sh" "$R/build" "$LAB" "$R/$k"
done
KIND=mixed HIGH=1 ENTRY=1 BIND=1 bash "$d/run.sh" "$R/build" "$LAB" "$R/mixed"
TXN=1 bash "$d/run.sh" "$R/build" "$LAB" "$R/txn"
for m in cp cm cl rp rm rl; do
  python3 -B "$OLD/tools/studies/ccpbank/edge.py" "$m" "$R/build" "$LAB" "$R/bounds" >"$R/bounds/$m.log"
done
bash "$OLD/tools/studies/ccpbank/control.sh" "$R/build" "$LAB" "$R/control"
for m in cp cm cl rp rm rl; do
  tail -n +4 "$R/control/$m" >"$R/regress/$m.log"
done
python3 -B "$d/results.py" "$R/build" "$LAB" "$R" >"$R/results.json"
```

HIGH in the mixed guest test selects the intact-image expectation inherited from the previous experiment. Keep it unset during the build. The results file includes input hashes and abbreviated guest output. Runtime wall times are omitted.
