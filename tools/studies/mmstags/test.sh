set -eu
unset SLOW_DMA MMS_ALIAS
cp ../mmsobjects/{setup.sh,expand.py,stress.mac,growth.mac} .
echo "$1" >mode
for v in cp dma rc;do
 bash setup.sh "$v"
 (
 cd "$v"
 python3 ../variants.py "$v" "$1"
 python3 ../cases.py "$1" "$v"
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
