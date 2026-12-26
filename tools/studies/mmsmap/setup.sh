set -eu
mkdir "$1"
cp ../mmsgateway/{dispatch.mac,gate.mac,gen.py,pages.mac,run.py,size.py,rc.mac} "$1/"
cp ../mmscompare/core.mac ../mmsservices/{suite.py,services.mac} ../mmsreside/{hold.mac,checkclient.mac} "$1/"
cd "$1"
python3 suite.py
if [ "$1" = rc ];then
 ln -s ../../mmsreside/rcplus
elif [ "$1" = dma ];then
 ln -s ../../mmsbankdma/cpplus
 cp ../../mmsdma/cp.mac .
 python3 ../../mmsdma/direct.py
else
 ln -s ../../mmsreside/cpplus
 cp ../../mmsexx/{cp.mac,prep.mac} .
 python3 ../../mmsexx/adapt.py
fi
python3 ../adapt.py "$1"
