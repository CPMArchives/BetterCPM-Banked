# Resolver lifecycle and second-pass investigation

26 December 2026 · Disposable Banked profiles based on 34bf5c2c · [Console evidence](results.txt) · [Decision proposal](../../decisions/pending/2026-12-26-ecp-interface.md)

All four profiles reproduced a cancellation defect in the experimental ECP. The same four passed the changed behaviour. This is a prototype finding for central review. No release contains this ECP.

| Guest input or action | Previous | Trial |
|---|---|---|
| BETA publishes FIRST, then another response | Second refused, FIRST runs | Same |
| COMBO returns ECHO with a semicolon while QUEUED is pending | Literal semicolon, then QUEUED | Same |
| DELTA returns %DOC% | Variable becomes an executable command | No substitution, ordinary miss |
| ENTER returns RENAMEIT | Alias executes | No alias expansion, ordinary miss |
| SUBMIT STOP runs ABORTME, which replies then signals batch failure | Rest of batch deleted, SHOULDSTOP still runs | Both discarded |
| GOGO returns SUBMIT NEXT, whose first line is BETA | New fallback enters ECP again | Same |

The controlled failure uses the existing private Function 245 with DE=4253h during active SUBMIT, then JP 0. In src/banked/system.mac the batch failure sets the cancellation bit. The warm console handles CS_CANCEL and calls PDSWARM, which consumes that bit. The earlier ECP state survives separately. The change clears ECP state before CS_CANCEL when the bit is set. Six additional instruction bytes fit before the fixed session entry. The console remains 705 bytes and the common components and memory maps compare equal. A plain JP 0 after a successful reply is still a normal return. This does not prove Ctrl-C interception, an atomic commit contract or a general I/O rollback.

The second change branches past the comment and variable/alias stages directly to the length check. The original ECHO, named directory, core, CPX and loader paths still follow. This is not a fully literal argument ABI. A semicolon observed in one ECHO is not a general quoting rule. No test intentionally runs an infinite script. The finite second source demonstrates why a flag scoped to a dispatch cannot bound cross-source recursion.

The regression uses the parent LISTDOC resolver, four live XONE frames, BIG, SUBMIT, an unresolved rewrite and the maximum replacement. Each altered profile ran two maximum programs. No expanded MMS, FDF or hardware rerun is claimed.

## Reproduction

Start from the [coexistence lab](../2026-12-26-ecp-coexistence/README.md) after its builds. Copy this directory's Python scripts to the lab root. Keep ECP_PLATFORM set as in that study. Use the following in the lab root only.

~~~bash
set -e
mkdir policy
cp -R source shell policy/
cp build.py link.py run.py audit.py policy.py quick.py on.mac off.mac dma.mac ecp.mac policy/
ln -s ../inputs policy/inputs
(cd policy && python3 policy.py)
for p in cpmsim romwbw; do
  for k in 62 63; do
    python3 -B audit.py "$p" "$k"
    (cd policy && python3 -B build.py "$p" "$k" && python3 -B audit.py "$p" "$k" && python3 -B quick.py "$p" "$k" >"$p$k.quick")
  done
done
python3 check.py
~~~
