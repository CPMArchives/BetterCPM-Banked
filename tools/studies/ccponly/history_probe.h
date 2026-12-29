/* cpmsim only. Vary the cold composition constants before STARTCCP binds.
 * The disk, recovery checks, persistent header and actual binder are intact. */
#include <stdlib.h>
#include <stdio.h>
static void bc_before(void) {
    static int injected;
    static const unsigned char signature[] = {
        0x21,0xc0,0,0x22,0xf8,0x72,0x21,0x80,0,0x22,0xfa,0x72,
        0x21,0,1,0x22,0xfc,0x72,0xcd
    };
    if (injected || selbnk || PC<0x4c1b || PC>0x4c50) return;
    for (unsigned i=0;i<sizeof signature;i++)
        if(getmem(PC+i)!=signature[i]) return;
    unsigned size=atoi(getenv("TEST_HISTORY"));
    if ((size!=0 && size!=128 && size!=192) ||
        getmem(PC+27)!=0x11 || getmem(PC+28)!=0xb4 || getmem(PC+29)!=0x70) exit(94);
    unsigned base=0x72f4-384-size;
    putmem(PC+1,size);
    putmem(PC+28,base&255);
    putmem(PC+29,base>>8);
    injected=1;
    FILE *out=fopen("cold.trace","w");
    if(!out) exit(95);
    fprintf(out,"%u",size);
    fclose(out);
}
static void bc_after(void) {}
