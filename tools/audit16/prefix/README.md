# Reproduce the Banked warm prefix checks

Use absolute paths for the released seed KIT, a maintenance checkout MAINT containing the pinned source, and the [warm study emulator inputs](../warm/README.md). Run in a clean checkout of this change with assertions enabled. Only the disposable second tree receives the four corrected product inputs. Never boot intermediate or unrepaired media.

```sh
set -eu
w=$(mktemp -d)
mkdir "$w/src" "$w/traces"
git archive HEAD src tools profiles metadata sdk specifications third_party docs/user | tar -x -C "$w/src"
rev=15025239a52890595104f8063cd0a9e5e1f5dda0
for f in tools/banked_cpx.py tools/banked_release_media.py tools/ccp15/frontend.inc tools/ccp15/integrate.py
do
  git -C "$MAINT" show "$rev:$f" > "$w/src/$f"
done
sed -i.bak 's/console\.mac/application-input.inc/' "$w/src/tools/banked_cpx.py"
git -C "$MAINT" show "$rev:packaging/banked-1.5.1/qualified-images.json" > "$w/manifest.json"
python3 -B tools/test_console_owners.py
bash tools/ccp15/build.sh "$KIT" "$w/release"
(cd "$w/src" && bash tools/ccp15/build.sh "$KIT" "$w/maintenance")
python3 -B tools/audit16/prefix/check.py "$w/release" "$w/maintenance" "$w/manifest.json" > "$w/results.json"
cmp docs/engineering/evidence/ccp16-prefix/comparison.json "$w/results.json"
export PYTHONPATH=tools:tools/ccp15
s=tools/audit16/warm
python3 -B "$s/observe.py" "$CP_SOURCE" "$w/maintenance/composed" > "$w/traces/cpmsim.jsonl"
python3 -B "$s/observe.py" "$RC_SOURCE" "$w/maintenance/composed" "$ROM" > "$w/traces/romwbw.jsonl"
python3 -B "$s/check.py" "$w/manifest.json" "$w/maintenance" "$w/traces" > "$w/traces/layout.json"
diff -ru docs/engineering/evidence/ccp16-warm "$w/traces"
```

For direct byte comparisons with saved parent builds, use diff -qr on corresponding composed directories. The script checks complete SHA-256 inventories against both pinned manifests so the parent builds need not be retained. It uses the already matched driver image to bind the platform-specific FAIL operand. The guard error labels are at the established offsets beyond the prefix. Neither the shell nor its symbol table is an assembly input. The unstaged form has a three-byte direct load where the staged form calls the eight-byte driver prologue. The comparison checks that prologue separately.
