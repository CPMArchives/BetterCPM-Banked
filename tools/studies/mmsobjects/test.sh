set -eu
cp ../mmsspace/{setup.sh,compact.py} .
unset SLOW_DMA MMS_ALIAS
for v in cp dma rc;do
 bash setup.sh "$v" move
 (
 cd "$v"
 python3 ../expand.py "$v"
 m=cp63
 if [ "$v" = rc ];then m=rc63;fi
 for c in study alias;do
  python3 -B run.py "$m" "$c" >"$c.txt" 2>&1 &
  if [ "$c" = study ];then s=$!;else a=$!;fi
 done
 wait "$s"
 wait "$a"
 ) &
 case "$v" in cp) one=$!;;dma) two=$!;;rc) three=$!;;esac
done
wait "$one"
wait "$two"
wait "$three"
python3 report.py
