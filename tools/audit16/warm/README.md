# Warm return study reproduction

Use the study checkout, a clean checkout of maintenance source 15025239a52890595104f8063cd0a9e5e1f5dda0 at MAINT, and the released input KIT. Use the [Phase C observer prerequisites](../kernel/README.md) for CP_SOURCE, RC_SOURCE and ROM. The RC2014 source directory must already have matching built objects. Use absolute paths and Python with assertions enabled. No network or live disks are needed once inputs are present.

The comparison uses the separation parent plus four product inputs from the maintenance revision. The sole manual reconciliation redirects the staging edit for LINEBUF to its new source file. In particular, keep the maintenance composition checks and SHLL PENDING adjustment. A fresh build is checked against all 20 hashes in the maintenance manifest. Do not boot intermediate images.

```sh
set -eu
w=$(mktemp -d)
mkdir "$w/src" "$w/results"
git archive 172e04395042034d1a880c4adee1dc91ff2277c1 src tools profiles metadata sdk specifications third_party docs/user | tar -x -C "$w/src"
rev=15025239a52890595104f8063cd0a9e5e1f5dda0
for f in tools/banked_cpx.py tools/banked_release_media.py tools/ccp15/frontend.inc tools/ccp15/integrate.py
do
  git -C "$MAINT" show "$rev:$f" > "$w/src/$f"
done
sed -i.bak 's/console\.mac/application-input.inc/' "$w/src/tools/banked_cpx.py"
git -C "$MAINT" show "$rev:packaging/banked-1.5.1/qualified-images.json" > "$w/manifest.json"
(cd "$w/src" && bash tools/ccp15/build.sh "$KIT" "$w/build")
export PYTHONPATH=tools:tools/ccp15
s=tools/audit16/warm
python3 -B "$s/observe.py" "$CP_SOURCE" "$w/build/composed" > "$w/results/cpmsim.jsonl"
python3 -B "$s/observe.py" "$RC_SOURCE" "$w/build/composed" "$ROM" > "$w/results/romwbw.jsonl"
python3 -B "$s/check.py" "$w/manifest.json" "$w/build" "$w/results" > "$w/results/layout.json"
diff -ru docs/engineering/evidence/ccp16-warm "$w/results"
```

To check saved observations against the rebuilt media without a fresh guest run, pass docs/engineering/evidence/ccp16-warm as the last argument to check.py and compare stdout to layout.json. Addresses in layout.json are Bank 0 hexadecimal values. The checker deliberately pins this revision's instruction patterns and selected stack values. Reassess changes before updating these expectations.

Each JSON line identifies the original driver disk before cpmcp adds five temporary files. The four legal programs load BC with A51Ch, then execute RET, JP 0, Function 0 via JP 5 or JP to the profile's BIOS WBOOT vector. Observation starts at application PC 0103h with the marker. WBIG is a 65,536-byte zero file. Its observation starts at CVREJECT and requires the size diagnostic. The harness requires the prompt after each case.

Each sample is a selected Bank 0 PC/SP pair in hex. The asterisk marks the first observed instruction in 1E00h–3FFFh, even if outside the selected list. Sampling ends at the warm loop transfer at 1E85h. This does not detect reads of shell data, prove the identity of every indirect call, measure stack depth or observe all instructions on all banks. The observer modifies the host emulator only. The checker's addresses describe the default composition before any optional runtime hook substitution.
