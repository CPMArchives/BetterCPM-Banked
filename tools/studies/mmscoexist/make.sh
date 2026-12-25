set -eu
mkdir iobin
cp mmspause/build.py iobin/
python3 - <<'PY'
from pathlib import Path as P
s=P('mmspause/probe.c').read_text().replace('phase%2?16:1','phase%2?(phase==181?16:atoi(getenv("BURST"))):1').replace("'A'+nrx++","'A'+(nrx++%16)").replace('if(dt>=73720','if(getenv("TICKS") && dt>=73720')
s=s.replace('if(!active)return;', '''if(!active)return;
#ifndef PROBE_CP
 if(now-epoch>8500000)abort();
#endif''').replace('if(id==186)active=0;', '''if(id==186)active=0;
#ifndef PROBE_CP
 if(id==191)fprintf(logio,"pages%u %u\\n",bankreg[0],bankreg[1]);
#endif
 fflush(logio);''')
s+='''\n#ifndef PROBE_CP
void lab_rx(int c,int over){if(phase)fprintf(logio,"rx%d %d\\n",c,over);}
#endif\n'''
P('iobin/probe.c').write_text(s)
f=P('iobin/build.py')
f.write_text(f.read_text().replace("k=s.rindex", """ac=root/'acia.c'
ac.write_text(ac.read_text().replace('if (acia->trace)\\\\n\\\\t\\\\tfprintf(stderr, "ACIA rx.', 'extern void lab_rx(int,int);lab_rx(acia->rxchar,acia->status & 32);\\\\n\\\\tif (acia->trace)\\\\n\\\\t\\\\tfprintf(stderr, "ACIA rx.'))
assert 'lab_rx' in ac.read_text()
k=s.rindex"""))
PY
sed 's|dir=$PWD/mmspause|dir=$PWD/iobin|; /mkdir "\$1"/d' mmspause/make.sh | bash -se -- iobin
