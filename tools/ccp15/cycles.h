/* Observe service boundaries shared by the baseline and the relocated CCP.
   cpmsim base 63 only. No writes to guest state. */
#include <stdio.h>
#include <stdlib.h>
static void bc_before(void) {
    static FILE *log;
    static Tstates_t begin;
    static unsigned started,changes,previous,enabled;
    if(!selbnk && PC==0x25e7) {
        begin=T;
        started=1;
        changes=previous=enabled=0;
    }
    if(!started) return;
    if(selbnk!=previous) {changes++; previous=selbnk;}
    if(selbnk==2 && IFF==3) enabled++;
    if(!selbnk && PC==0x4994) {
        if(!log) log=fopen(getenv("CCP_CYCLES"),"w");
        if(!log) exit(86);
        fprintf(log,"%llu %u %u\n",(unsigned long long)(T-begin),changes,enabled);
        fflush(log);
        started=0;
    }
}
static void bc_after(void) {}
