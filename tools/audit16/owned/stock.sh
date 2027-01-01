set -eu
export PYTHONPATH="$1/tools:$1/tools/ccp15:$1/tools/audit16"
for key in base/cpmsim-63 base/cpmsim-62 plain/cpmsim-63 tc/cpmsim-63
do
 SUBMIT_PROFILE="$key" python3 -B stock.py "$2" "$3/maintenance" "$4/run-$(echo "$key"|tr / -)"
done
