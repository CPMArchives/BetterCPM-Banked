set -eu
export PYTHONPATH="$1/tools:$1/tools/ccp15"
python3 -B build.py "$2" "$3" "$4" > "$4.jsonl"
cp "$4.jsonl" "$4/links.jsonl"
