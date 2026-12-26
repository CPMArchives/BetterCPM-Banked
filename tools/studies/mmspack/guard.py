from pathlib import Path
f=Path('watch.c')
s=f.read_text().replace('#include <stdio.h>', '''#include <stdio.h>
#include <stdlib.h>
static unsigned guard_start, guard_end, hits, tail, gap32, enabled, checks;
''').replace(' if(w)writes++;',''' if(enabled){
    checks++;
    if(a>=guard_start && a<guard_end)hits++;
    if(a>=0x1ee0 && a<0x1f00)gap32++;
    if(a>=0x1f00 && a<0x1f80)tail++;
 }
 if(w)writes++;''').replace(' static FILE *out;', ''' static FILE *out;
 if(id==204)enabled=0;
 if(id==202 && !enabled){
    int n=atoi(getenv("PAGES"));
    if(n!=1 && n!=2)abort();
#ifdef BANK_CP
    guard_start=0x13a1;guard_end=0x13b8+n*256;
#else
    guard_start=0x13ce;guard_end=0x1400+n*256;
#endif
    if(getenv("PRESERVE") && *getenv("PRESERVE")==49)guard_start+=8;
    enabled=1;
 }''').replace('%04x %04x','%04x %04x %u %u %u %u %u %u').replace(',lo,hi);',',lo,hi,guard_start,guard_end,hits,tail,checks,gap32);')
f.write_text(s)
