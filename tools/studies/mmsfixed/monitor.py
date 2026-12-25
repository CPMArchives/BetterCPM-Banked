"""Instrument a disposable expanded cpmsim tree prepared by mmsreside."""
from pathlib import Path
def edit(path, key, text):
    p=Path('runtime')/path
    s=p.read_text()
    assert s.count(key)==1
    p.write_text(s.replace(key,text))
key='T += (*op_sim[memrdr(PC++)])();'
edit('z80core/simz80.c',key,'''if(PC>=0xff9b && PC<=0xffce){
            extern void sample_stack(unsigned,unsigned);
            sample_stack(PC,SP);
        }
        '''+key)
key='static void mark(unsigned id,unsigned long long now){'
edit('cpmsim/srcsim/simio.c',key,'''static unsigned active, entry_sp, calls, samples, changed, low_sp;
void sample_stack(unsigned pc,unsigned sp){
 if(!active)return;
 if(pc==0xff9b){entry_sp=sp; calls++;}
 if(pc>=0xffa2){
  samples++;
  if(sp!=entry_sp)changed++;
  if(sp<0x9000)low_sp++;
 }
}
'''+key+'''
 if(id==201)active=1;
 if(id==202)active=0;
''')
edit('cpmsim/srcsim/simio.c','fflush(out);\n ticks=', '''fflush(out);
 static FILE *st;
 if(!st)st=fopen("sptrace","w");
 fprintf(st,"%u %u %u %u %u\\n",id,calls,samples,changed,low_sp);
 fflush(st);
 calls=samples=changed=low_sp=0;
 ticks=''')
