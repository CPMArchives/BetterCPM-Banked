"""Instrument the disposable mmsfixed emulator, preserving its NMI entry."""
from pathlib import Path
def edit(path,key,body):
    p=Path("runtime")/path
    s=p.read_text()
    assert s.count(key)==1
    p.write_text(s.replace(key,body))
io="cpmsim/srcsim/simio.c"
core="z80core/simz80.c"
edit(io,"static unsigned active,",'''unsigned client;
static unsigned active,''')
edit(io,"if(id==201)active=1;", "if(id==201){active=1;client++;}")
edit(io,"wp_common = data;",'''wp_common = data;
        FILE *p=fopen("nmi","a");
        fprintf(p,"port23 %02x\\n",data);
        fclose(p);''')
edit(core,'#include "sim.h"','#include <stdio.h>\n#include <stdlib.h>\nextern unsigned client;\n#include "sim.h"')
key='if (int_nmi) {'
edit(core,key,'''if(client==2 && PC==0xffb0 && selbnk==256 && getenv("FORCE_ENTRY")){
            int_nmi=true;
        }
        if(int_nmi){
            FILE *p=fopen("nmi","a");
            fprintf(p,"entry pc=%04x sp=%04x bank=%d split=%04x wp=%02x iff=%d before=%02x%02x vector=%02x%02x\\n",
             PC,SP,selbnk,segsize,wp_common,IFF,memrdr((WORD)(SP-2)),memrdr((WORD)(SP-1)),memrdr(0x66),memrdr(0x67));
            fclose(p);
        }
        '''+key)
key='PC = 0x66;'
edit(core,key,key+'''
            FILE *p=fopen("nmi","a");
            fprintf(p,"land pc=%04x sp=%04x after=%02x%02x\\n",PC,SP,memrdr(SP),memrdr((WORD)(SP+1)));
            fclose(p);
            exit(66);''')
key='static void mark(unsigned id,unsigned long long now){'
edit(io,key,key+'''
        FILE *p=fopen("nmi","a");
        fprintf(p,"marker %u wp=%02x\\n",id,wp_common);
        fclose(p);''')
