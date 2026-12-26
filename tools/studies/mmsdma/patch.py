from pathlib import Path
p=Path('runtime/cpmsim/srcsim/simio.c')
s=p.read_text()
assert '[ 32]' not in s and 'static void mark(' in s
s=s.replace('static void mark(',Path('device.c').read_text()+'\nstatic void mark(').replace('static FILE *out;\n if(!out)','dma_mark(id);\n static FILE *out;\n if(!out)')
s=s.replace('[ 23] = mmup_in,','[ 23] = mmup_in, [36] = read_dma,').replace('[ 23] = mmup_out,','[ 23] = mmup_out, [32]=unitlo,[33]=unithi,[34]=loclo,[35]=lochi,[36]=startdma,')
assert 'dma_mark(id);' in s
p.write_text(s)
