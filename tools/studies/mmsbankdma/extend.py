from pathlib import Path
p=Path('../mmsdma/device.c').read_text()
i=p.index('static void dma_mark')
p=p[:i]+Path('switch.c').read_text()+p[i:]
p=p.replace(' static FILE *f;', ' static FILE *f;').replace(' static unsigned long long last;', ' static unsigned long long last;').replace('stamp-last);','stamp-last,volume);').replace('%llu\\n",id,','%llu %llu\\n",id,').replace('fflush(f);last=', 'fflush(f);volume=0;check_case(id);last=')
Path('device.c').write_text(p)
s=Path('../mmsdma/patch.py').read_text().replace('[36]=startdma,','[36]=blockout,[37]=countout,')
exec(s)
