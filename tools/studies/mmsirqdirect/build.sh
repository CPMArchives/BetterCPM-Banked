set -eu
cd "$(dirname "$0")"
mkdir -p build
cp ../mmsirqready/build/ch375.h build/
python3 - <<'PY'
from pathlib import Path
s=Path('../mmsirqready/build/rc.sh').read_text()
i=s.index('ac=root/')
s=s[:i]+r"""k='bankreg[addr & 3] = val;'
assert s.count(k)==3
s=s.replace(k,'''if(active && (addr & 3)==0 && total+cpu_z80.tstates-epoch<5200){
 static FILE *pages;
 if(!pages){pages=fopen("pages","w");setbuf(pages,NULL);}
 fprintf(pages,"%llu %04x %u %u\\n",total+cpu_z80.tstates-epoch,cpu_z80.M1PC,bankreg[0],val);
} bankreg[addr & 3] = val;''')
k='if(active && cpu_z80.M1 && total+cpu_z80.tstates-epoch<5200 &&'
assert s.count(k)==1
s=s.replace(k,'''if(cpu_z80.M1 && bankreg[0]==50 && bankreg[1]==51 && bankreg[3]==63 && (addr==0x13ed || addr==0x4028 || addr==0xfb5b || addr==0x57ec)){
 static FILE *routes;
 if(!routes){routes=fopen("routes","w");setbuf(routes,NULL);}
 unsigned sp=cpu_z80.R1.wr.SP;
 unsigned lo=ramrom[(51<<14)+0x2ffe];
 unsigned hi=ramrom[(51<<14)+0x2fff];
 fprintf(routes,"%llu %04x %04x %04x %02x %02x\\n",total+cpu_z80.tstates,addr,sp,lo+256*hi,r,ramrom[(50<<14)+0x13ed]);
} '''+k)
"""+s[i:]
Path('build/rc.sh').write_text(s)
PY
bash build/rc.sh "$KIT" "$PWD/build/rcplus"
