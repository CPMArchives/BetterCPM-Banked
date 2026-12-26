set -eu
mkdir -p "$LOGS"
for v in cp rc; do for f in D B; do
 (N=$1$v$f bash mmsformat/test.sh "$v" "$f" >"$LOGS/$v$f" 2>&1 || tail "$LOGS/$v$f")&
done; done
wait
