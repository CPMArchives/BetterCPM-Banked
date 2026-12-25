set -eu
unset SLOW_DMA MMS_ALIAS
mkdir fault
cp dma/*.{mac,py} fault/
cp -R ../mmsbankdma/runtime fault/
cd fault
python3 - <<'PY'
from pathlib import Path
p=Path("runtime/cpmsim/srcsim/simio.c")
s=p.read_text().replace("static void startdma(BYTE cmd){","static unsigned countdown;\nstatic void startdma(BYTE cmd){\n if(countdown && !--countdown){ready=0;dmaresult=1;rejected++;return;}")
s=s.replace("dma_mark(id);","if(id==234)countdown=2;\n dma_mark(id);")
assert "countdown=2" in s
p.write_text(s)
p=Path("checkclient.mac")
p.write_text(p.read_text().replace("        CALL FREEALL",Path("../fault.mac").read_text()+"        CALL FREEALL"))
PY
(cd runtime/cpmsim/srcsim && make -B -j4 CC=cc INFOPANEL=NO WANT_SDL=NO MODE=RELEASE DEBUG= ROM_QUALIFY=NO SIM=../stage/cpmsim all)
cp runtime/cpmsim/stage/cpmsim cpplus
python3 -B run.py cp63 study >study.txt 2>&1
