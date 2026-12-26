set -eu
cd "$(dirname "$0")/.."
export ROUTE=tail
sed '/^ python3 -B run.py/i\ python3 ../../mmsq10/example.py
s/^cd .*dirname.*/:/' mmsirqroutes/run.sh | bash -s "$1"
