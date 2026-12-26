set -eu
cd "$(dirname "$0")"
mkdir -p build
cp ../mmscompareirq/build/ch375.h build/
python3 - <<'PY'
from pathlib import Path as P
s=P('../mmscompareirq/build/rc.sh').read_text()
s=s.replace('dt>=40000+period*count','dt>=(getenv("START_T") ? atoi(getenv("START_T")) : 50)+period*count')
s=s.replace('period=i==0?640:i==1?7680:i==2?73720:0;', 'period=i==0?640:i==1?7680:i==2?73720:0; if(getenv("BADREQ"))period=i==0?640:0;')
s=s.replace('count<16 && dt', 'count<(getenv("BADREQ") ? 1 : 16) && dt')
s=s.replace('static unsigned phase,','static unsigned offset,trial,phase,').replace('phase=id;epoch=now;', 'phase=id;epoch=now;offset=(trial++*24)%640;')
s=s.replace('if(getenv("BADREQ"))period=', 'if(getenv("SWPHASE"))period=640; if(getenv("BADREQ"))period=').replace('1 : 16)', '1 : getenv("SWPHASE") ? 5 : 16)').replace('dt>=(getenv("START_T")', 'dt>=(getenv("SWPHASE") ? offset : getenv("START_T")')
k='if(cpu_z80.M1 && addr==0x5600'
assert s.count(k)==1
# Inject the observer after generating the parent emulator.
s=s.replace('ac=root/',"""s=s.replace('if(cpu_z80.M1 && addr==0x5600', '''if(active && cpu_z80.M1 && total+cpu_z80.tstates-epoch<12000){
 unsigned sp=cpu_z80.R1.wr.SP;
 if(addr==0xf61b || addr==0xf63a || addr==0xfd59 || total+cpu_z80.tstates-epoch<3100 || addr==5 || addr==0xfd00 || addr==0xfd86 || addr==0x13e8 || addr==0xfd8c || addr==0xfdc3 || addr==0xb907 || addr==0x1456 || addr==0x1476 ||
   (bankreg[0]==64 && (addr==0x206d || addr==0x2072 || addr==0x2075 || addr==0x1419 || addr==0x2078 || addr==0x4a3 ||
     (sp>=0x20e9 && sp<=0x20ff && cpu_z80.IFF1))))
    fprintf(logio,"step %llu %u %u %u %u %u %u %u\\\\n",total+cpu_z80.tstates-epoch,addr,sp,cpu_z80.IM,cpu_z80.IFF1,bankreg[0],bankreg[3],bankreg[2]);
 } if(cpu_z80.M1 && addr==0x5600''')
ac=root/""")
P('build/rc.sh').write_text(s)
PY
bash build/rc.sh "$KIT" "$PWD/build/rcplus"
