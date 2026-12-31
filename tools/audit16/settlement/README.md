# Disposable session settlement experiment

Use the two corrected base 63K driver images produced by the [prefix comparison](../prefix/README.md). CONTROL is that maintenance build's composed directory. Use absolute paths for the [observer inputs](../warm/README.md). Use a temporary directory without spaces. The host build uses the existing local emulator sources, z80asm and cpmtools. The script refuses mismatched image hashes. It must never be run against live media.

```sh
set -eu
export PYTHONPATH=tools:tools/ccp15
w=$(mktemp -d)
s=tools/audit16/settlement
python3 -B "$s/run.py" "$CP_SOURCE" "$CONTROL" "$w/cp" > "$w/cpmsim.jsonl"
python3 -B "$s/run.py" "$RC_SOURCE" "$CONTROL" "$w/rc" "$ROM" > "$w/romwbw.jsonl"
python3 -B "$s/check.py" "$w"
for f in cpmsim romwbw
do
  cmp "$w/$f.jsonl" "docs/engineering/evidence/ccp16-settlement/$f.jsonl"
done
```

To replay only the evidence checks, run `python3 -B tools/audit16/settlement/check.py docs/engineering/evidence/ccp16-settlement`. These are experimental instruments. Do not install the trial or treat the instrumented emulator as an ordinary reference run.

## Method

Each case boots a separate disk copy. WBIG.COM has 65,536 bytes. WREAD.COM has one record. WJOB.SUB submits WBIG with or without a remaining ECHO line. The harness arms after the initial prompt. It captures the operation in C at 1FFBh. For tagged-last it models a producer publishing 2 at 200Eh after the successful Function 19 path. This is an emulator write, not a tested implementation of the producer. The read case substitutes a nonzero sequential-read result at 19D7h. The nonzero-user fixtures select user 7 by setting the private user byte at refusal. They test the cancellation routine's immediate caller context only.

The two control cases leave the shell and its cancellation vector in place. In the other cases the emulator intervenes at CVREJECT, before the diagnostic. It changes the two text operands and the cancellation call, fills the Bank 0 shell span 1E00h–3FFFh with HALT and uses the abandoned load path at 199Fh–1A55h as a one-shot fixture. It refuses an active association. No release image code is edited on disk. These guest changes are deliberate. They cannot establish production placement or restartability.

The trial uses private Function 32 and an explicit A0 queue FCB. The observer checks the drive byte, name and current user at every sampled private Function 19 entry. The failed case substitutes FFh without issuing the delete. Before and after replace three bytes at the chosen boundary with a transfer to CVCANCEL. The extra cpmsim repair variant saves the user before publishing 80h and moves to 81h before a single restoration attempt. Repeat interrupts that attempt before its Function 32 call. There is no automatic retry of a filesystem mutation.

The harness requires matching diagnostic text on the terminal and checks the disk directory with cpmls after stopping the emulator. It parks at the first handoff instruction or the trial stop, allowing output to drain before closing the process. It never attempts to run a missing shell. No queue state is inferred from console text.

## JSON fields

Each row records the original driver image digest, profile and case. Integers are decimal. reason is the incoming character code. file_op is the producer's close or delete function, zero when no submitted record was observed. active and end_active describe 004Ah. user and end_user are private BDOS user numbers. deletes counts private Function 19 calls after refusal. result samples A at the trial delete return site, with 256 meaning unsampled. queue reports the presence of the queue name in the post-run disk directory. injected counts the synthetic read error only.

shell_calls counts entries to 1E06h. Any instruction in the excluded Bank 0 shell range fails a shell-absent run. changes is the count of differing bytes there at the endpoint, not a log of memory reads or transient writes. prefixes counts visits to the replay routine. assoc, pds and dma count the return stub, PDS warm and DMA reset entries. clean marks arrival just before the handoff stack change. latch is the masked cancellation bit. An expected stop or a reproduced limitation is a matching observation, not a successful recovery.
