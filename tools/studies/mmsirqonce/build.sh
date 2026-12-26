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
"""+s[i:]
Path('build/rc.sh').write_text(s)
PY
bash build/rc.sh "$KIT" "$PWD/build/rcplus"
