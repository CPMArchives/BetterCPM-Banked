set -eu
unset SLOW_DMA MMS_ALIAS
for name in exx dma rc; do
 mkdir "$name"
 cp ../mmsgateway/{dispatch.mac,gate.mac,gen.py,pages.mac,run.py,size.py,rc.mac} "$name/"
 cp ../mmscompare/core.mac ../mmsservices/{suite.py,services.mac} ../mmsreside/{hold.mac,checkclient.mac} "$name/"
 (
 cd "$name"
 python3 suite.py
 if [ "$name" = rc ];then
  machine=rc63
  ln -s ../../mmsreside/rcplus
  sed 's/@map@/118/g;s/@app@/52/g;s/@port@/120/g' ../access.mac >> pages.mac
 else
  machine=cp63
  sed 's/@map@/24/g;s/@app@/1/g;s/@port@/21/g' ../access.mac >> pages.mac
  if [ "$name" = dma ];then
   ln -s ../../mmsbankdma/cpplus
   cp ../../mmsdma/cp.mac .
   python3 ../../mmsdma/direct.py
   echo "  shutil.copyfile(w/'dma',tag+'.dma')" >> run.py
  else
   ln -s ../../mmsreside/cpplus
   cp ../../mmsexx/{cp.mac,prep.mac} .
   python3 ../../mmsexx/adapt.py
  fi
 fi
 python3 -B run.py "$machine" study >study.txt 2>&1
 python3 -B run.py "$machine" alias >alias.txt 2>&1
 ) &
 eval "pid_$name=$!"
done
wait "$pid_exx"
wait "$pid_dma"
wait "$pid_rc"
bash fault.sh >fault-build.log 2>&1
python3 report.py
