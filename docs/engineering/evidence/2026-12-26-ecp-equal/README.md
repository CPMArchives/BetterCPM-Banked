# Equal-count script replacement with hybrid ECP

[Console results](results.txt) · [Engineering decision](../../decisions/pending/2026-12-26-ecp-queue-writes.md) · [Earlier recovery profile](../2026-12-26-ecp-media/README.md)

The count-only comparison missed a legacy launch when one unread record was replaced by one new record. In the strongest case both records said PING. This lets the replacement inherit more credit and a shallower script level than a cooperating writer would receive.

## Verified results

| Target | Shell levels | Fixed MMS | TPA | Writer and operation checks | Shell regression |
|---|---:|---:|---:|---|---|
| cpmsim | 3 | 512 bytes | 63K | Pass | Pass |
| cpmsim | 4 | 512 bytes | 63K | Pass | Pass |
| RC2014 RomWBW | 3 | 506 bytes | 63K | Pass | Pass |
| RC2014 RomWBW | 4 | 506 bytes | 63K | Pass | Pass |

All 28 individual operation checks matched the expected charge. The four corrected configurations also returned 42 nested frames, ran 16 maximum-size COMs and reported 28 verified MMS transactions across eight boots. Both earlier cpmsim profiles reproduced the missed replacements. Separate cpmsim reruns of automatic and media recovery passed at both depths. As in the earlier native trial, the four-level SDK has 17 state bytes per frame and the three-level SDK retains 26. Results are experimental and emulator-only.

## What the guest should report

The test allowance is four units and the script limit is two. D2 means the first script level with two units left after admitting PING. E1 means the second level with one unit left. The replacement must cost exactly one additional unit. The test uses three distinct producers. SUBMIT announces a successful close, LEGACY is the unmodified BetterCP/M disk SUBMIT and DRI is the original CP/M 2.2 binary checked by digest and read back after installation.

| Case | Prior cpmsim | Required with adapter |
|---|---|---|
| Legacy replaces ECHO OLD with PING | D2 | E1 |
| Legacy replaces PING with PING | D2 | E1 |
| DRI replaces a one-record remainder | D2 | E1 |
| Cooperating SUBMIT replaces one record | E1 | E1 |
| Write through functions 21, 34 or 40 | D2 | E1 |
| Rename another file into the queue | D2 | E1 |
| Failed duplicate make | D2 | D2 |
| Other filename or same name in user 1 | D2 | D2 |

NEST2 replaces two remaining records with two records. Its next unannounced launch replaces one with one. The third launch must be refused before PING can reach the resolver. Neither the unread tail nor the typed AFTER may execute. Separate tests cover mixed writers in both directions, a multi-line DRI script and independent typed work after a cooperating script.

## Implementation and limits

A successful queue make, sequential write, random write, zero-fill random write or rename into A0:$$$.SUB clears the expected-count byte. Since the observer only charges nonempty queues, zero forces a new admission. Further writes before observation coalesce. The explicit post-close service still replaces zero with its prepaid marker FFh. Ordinary reads and the CCP's own count update never mark a new launch. This does not identify a writer. Direct media edits, metadata-only close and multiple independent publications between observations are outside this result.

The private file adapter calls a 104-byte routine at 0580h immediately after the existing device pin helper. It preserves the result in AF and HL and checks the current user, resolved drive, status and attribute-masked filename. For rename it checks the destination name. The call adds three bytes to the adapter. Its two relocated references in shared BDOS change by three bytes, verified at offsets 0584h and 08BAh. The unconditional comparison against an unchanged BDOS hash initially failed on these two operands. The checker now verifies those exact differences. Common code, fixed MMS and early entry remain identical. The earlier XONE hook and the separate FDF profile also use this range. This build uses the native shell overlay. It establishes no global reservation of 0580h.

## Reproduce

Use the completed base, corrected native checkout, emulator configuration and disposable output from the [media recovery study](../2026-12-26-ecp-media/README.md). Run `bash run.sh "$base" "$native" "$prior" "$dri"` here. The final argument is a local 1,280-byte original SUBMIT.COM with SHA-256 `58c1bffcd07a52e37939de20ce4799be92018a28846351928f4631ecebd27a5c`. No binary is included. Use a clean checkout and enable Python assertions. Each guest runs in a private directory. The script prints the work path and retains the detailed logs. The control images use the same probes and prior cpmsim adapter. The post-change runs repeat the shell chains, maximum COM and Phase F checks. Separate cpmsim runs also exercise automatic cancellation and helper faults.

The [three-level CONFIG association cross-check](association.md) covers both 63K guests and all twelve queue interruption cases.
