set -eu
mkdir -p "$LOGS"
for v in cp rc; do for f in direct translate; do
 (N=$1$v$f bash mmsdirect/test.sh "$v" "$f" >"$LOGS/$v$f" 2>&1 || tail "$LOGS/$v$f")&
done; done
wait
