# Run from tools/studies in a clean, disposable copy. See README.
set -eu
for mode in control fast planes; do
 for v in cp rc; do
  for kind in normal collision edge; do
   if [ "$kind" = edge ] && [ "$mode" = control ]; then continue; fi
   p="${kind#normal}$mode$v"
   test ! -e "$p"
   cp -r mmsfast "$p"
   (
    cd "$p"
    bash prepare.sh "$v" "$mode"
    cd "$v"
    case "$kind" in
      collision) python3 ../collision.py G ;;
      edge) python3 ../boundary.py G ;;
    esac
    python3 -B run.py "${v}63" study >x 2>&1
   )
  done
 done
done
python3 mmsfast/report.py .
