/* Host-only observer. Count actual instruction boundaries eligible for
   ordinary Z80 maskable interrupt delivery, without changing guest state. */
#include <stdio.h>
#include <stdlib.h>
static unsigned long long crossings,b2,exposed,bridge,enabled,markers;
static unsigned before_bank,active;
static FILE *file;
static void bc_before(void) {
    before_bank=selbnk;
    if(selbnk==2 && PC==0x3200) {
        if(!file) file=fopen(getenv("CCP_GATES"),"w");
        if(!file) exit(88);
        active=1;
        fprintf(file,"%llu %llu %llu %llu %llu %llu\n",
            crossings,b2,exposed,bridge,enabled,markers);
        fflush(file);
    }
    if(!active) return;
    unsigned allow=IFF==3 && !int_protection;
    if(selbnk==2 && PC>=0x3200 && PC<0x5200) {
        b2++;
        exposed+=allow;
    }
    if((selbnk==0 || selbnk==2) &&
        ((PC>=0x381d && PC<0x38f8) || (PC>=0x3920 && PC<0x3990))) {
        bridge++;
        enabled+=allow;
    }
    if(selbnk==0 && ((PC>=0x3990 && PC<0x3ad0) ||
                       (PC>=0x2493 && PC<0x2566))) markers+=allow;
}
static void bc_after(void) {
    if(active && before_bank!=selbnk) crossings++;
}
