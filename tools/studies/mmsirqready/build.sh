set -eu
cd "$(dirname "$0")"
mkdir -p build
cp ../mmsirqgap/build/ch375.h build/
python3 - <<'PY'
from pathlib import Path
s=Path('../mmsirqgap/build/rc.sh').read_text()
i=s.index('ac=root/')
s=s[:i]+r"""k='if(active && cpu_z80.M1 && total+cpu_z80.tstates-epoch<12000)'
assert s.count(k)==1
s=s.replace(k,'''if(active && cpu_z80.M1 && total+cpu_z80.tstates-epoch<5200 && ((bankreg[0]==64 && addr>=0x1565 && addr<0x1598 && r==0xfb)||addr==5||addr==0xfd66||addr==0xfd92||addr==0x206d||addr==0xfdc3)){
 static FILE *book;
 if(!book){book=fopen("book","w");setbuf(book,NULL);}
 unsigned char *mem=ramrom+(64<<14);
 fprintf(book,"%llu %04x %04x %02x %02x %02x %04x %d %d %d %d %04x %04x %04x %04x %04x\\n",total+cpu_z80.tstates-epoch,addr,cpu_z80.R1.wr.SP,cpu_z80.I,mem[0x3f3],mem[0x3f4],mem[0x20b7]+256*mem[0x20b8],cpu_z80.IM,cpu_z80.IFF1,bankreg[0],bankreg[3],cpu_z80.R1.wr.IX,cpu_z80.R1.wr.IY,mem[0x1468]+256*mem[0x1469],mem[0x146c]+256*mem[0x146d],cpu_z80.R2.wr.AF);
} '''+k)
"""+s[i:]
Path('build/rc.sh').write_text(s)
PY
bash build/rc.sh "$KIT" "$PWD/build/rcplus"
