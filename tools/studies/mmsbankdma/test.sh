set -eu
mkdir lab
cp ../mmsgateway/{dispatch.mac,gate.mac,gen.py,pages.mac,run.py,size.py} lab/
cp ../mmscompare/core.mac ../mmsservices/{suite.py,services.mac} ../mmsreside/{hold.mac,checkclient.mac} ../mmsdma/cp.mac lab/
cd lab
cp ../guest.py .
ln -s ../cpplus
python3 suite.py
python3 ../../mmsdma/direct.py
python3 ../driver.py
unset SLOW_DMA MMS_ALIAS
for mode in record bulk; do
 for rate in free charged; do
  for i in 1 2 3;do
   tag=$mode-$rate-$i
   (if [ "$rate" = charged ];then export SLOW_DMA=1;fi
    MODE="$mode" python3 -B run.py cp63 study >"$tag.txt" 2>&1)
   for ext in trace log dma;do cp boot-study-cp63.$ext "$tag.$ext";done
  done
 done
done
python3 ../report.py
