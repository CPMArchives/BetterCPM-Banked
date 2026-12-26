# Function 190 returns across BDOS and RSX routes

26 December 2026. BetterCP/M Banked 1.1 isolated cpmsim and RCZ80_std RomWBW 3.6.0 emulators. [Checked output](results.txt) and [parent return study](../mmsirqdirect).

**Conclusion.** The RC private exit is consistent with the observed native dispatch routes. A transparent high application wrapper using CALL for MAP can defeat the intended rejection of a low caller. This also happened with the old marker. Keep these two questions separate.

## Two stacks

1. In [gates.mac](../../../src/banked/gates.mac) OUTER checks origin and STATE. ENTER0 saves the application context, sets the private stack to 7000h and calls OSDISP. For RC the top word at 6FFEh must be 4017h. The private Function 190 exit recreates the required epilogue and switches stacks without returning to 4017h. The observer checks this word at every recorded 13EDh dispatch. cpmsim retains its own RET path.
2. [system.mac](../../../src/banked/system.mac), [build_banked_modules.py](../../build_banked_modules.py), [rsx-dispatch.inc](../../../src/banked/rsx-dispatch.inc) and [public-bdos.mac](../../../src/banked/public-bdos.mac) separate service gates, BIOS and public BDOS. Vector 128 uses NDR. Vectors 129–135 use granted optional leaves. Function 182 resolves services. F0h manages them. None of these mechanisms inserts a provider's continuation into the normal Function 190 exit. A TICK call in the synthetic page-zero proxy completes before forwarding. These are sequential entries. They do not demonstrate recursive BDOS from inside a provider.
3. The application stack is separate. CHKMAP in the generated dispatch.mac checks that SP is in 9100h–FCFFh and the immediate continuation is in 9000h–FCFFh. It cannot see that a second RET from the proxy at B700h may return into displaced low memory. The mapped UNMAP entry uses FD00h directly, bypassing page zero. See the [Q6 limits](../../../specifications/MMS-Q6-ACCESS.md).

## Paired guest trials

| Prefix | Arrangement | Result per platform |
|---|---|---|
| f0t | Bare CALL 5, TICK loaded, sequential TICK then tail jump, unload | Original mixed client passed |
| g0p | One application wrapper with a post-call return, MAP tail jump | 42 paired returns |
| g0d | Two application wrapper frames, MAP tail jump | 84 paired returns |
| g0s | Seven successive TICK admissions and removals | 294 paired returns |
| h0n | Resolve NDR and TICK, invoke S0 with C=190, check TICK relative to S0 | Seven successful snapshots, S1–S7 verified in order, 294 paired returns |
| g0o | High CALL proxy with diagnostic UNMAP before a low return | One unexpected mapping detected and released |
| g0m | Same diagnostic with previous RC marker, cpmsim unchanged | Same result |

The two diagnostic trials are positive evidence of a limitation. Their client synthesizes a rejection after cleanup so the test can finish. They do not count as safe transparent forwarding. The initial unguarded version of the proxy halted cpmsim at B076h. The RomWBW trial stopped progressing in CHAIN and was interrupted. No inference about its final PC is required. A subsequent instrumented rerun establishes the cause without executing a displaced continuation. The initial ordinal probe assumed seven-byte spacing on both platforms. The actual 63K images use four on cpmsim and seven on RC. The final h0n run checks each resolved difference.

All 14 final boots passed their expected checks including all 15 selectors, mapped release and negative probes, BIOS and register guards, and two 64,512-byte TPA probes each. The six direct RC runs recorded 6,828 expected OS frames and 2,936 ordinary return jumps at 10 T. Each timed run retained the 205 T handoff and 209 T through the EI delay. Fixed usage was 512 bytes on cpmsim and 506 on RC. The separate RC dispatch patch remains 24 bytes. No production sources or firmware changed.

## Proposed compatibility rule

Generic transparent interceptors should restore their frames and jump to the next gateway for Function 190. This avoids having to read a potentially invalid block. A knowledgeable forwarder may postprocess ordinary nonmapping calls if it preserves the interface. The selective proxy assumes known valid test addresses. The observer knows the fixed high fixture block at ADF9h. Neither is a general validator. Mapping-aware applications remain responsible for all continuations until UNMAP. No claim covers arbitrary providers, unsupported bank-zero reentry, physical hardware, third-party code or every simultaneous module combination. An additional bank-zero CALL frame would require a different exit or prior refusal.

## Repeat

From tools/studies with the mmsirqdirect emulator built, fresh prefixes and no inherited options, run the following. The reporter checks wrapper markers before excluding them from the parent selector check. Marker 237 identifies a diagnostic release, 203 and 255 surround forwarded calls, and 225 and 226 encode each ordinal and completed NDR snapshot.

```sh
ROUTE=tail bash mmsirqroutes/run.sh f0t
ROUTE=post bash mmsirqroutes/run.sh g0p
ROUTE=double bash mmsirqroutes/run.sh g0d
ROUTE=slots bash mmsirqroutes/run.sh g0s
ROUTE=slots NDRCHECK=1 bash mmsirqroutes/run.sh h0n
ROUTE=observe bash mmsirqroutes/run.sh g0o
MARKED=1 ROUTE=observe bash mmsirqroutes/run.sh g0m
python3 mmsirqroutes/report.py
```
