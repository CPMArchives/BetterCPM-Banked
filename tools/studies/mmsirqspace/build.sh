set -eu
cd "$(dirname "$0")"
mkdir -p build
cp ../mmsirqswitch/build/ch375.h build/
python3 - <<'PY'
from pathlib import Path
s=Path('../mmsirqswitch/build/rc.sh').read_text()
idx=s.index('ac=root/')
s=s[:idx]+"""store='ramrom[(bankreg[bank] << 14) + addr] = val;'
assert s.count(store)>=1
s=s.replace(store,'''if(bankreg[bank]==63 && ((addr>=0x3603 && addr<0x3640)||(addr>=0x3ca2 && addr<0x3dca))){
 static FILE *track;
 if(!track){track=fopen("writes","a");setbuf(track,NULL);}
 fprintf(track,"%04x %02x %04x %d\\\\n",addr+0xc000,val,cpu_z80.M1PC,bank);
} '''+store)
"""+s[idx:]
Path('build/rc.sh').write_text(s)
PY
bash build/rc.sh "$KIT" "$PWD/build/rcplus"
