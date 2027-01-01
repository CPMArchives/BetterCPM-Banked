#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void bc_after(void){}
static void bc_before(void){
    static unsigned char expected[65536];
    static FILE *events;
    static unsigned stage;
    if(selbnk)return;
    unsigned char *m=memory[0];
    unsigned pos=PC;
    if(pos!=0x1200 && pos!=0x1009 && pos!=0x5800 && pos!=0x190f &&
       pos!=0x4c1b && pos!=0x3f33 && pos!=0x3df6 && pos!=0x1ff8)return;
    if(!events){
        FILE *in=fopen("bank","rb");
        if(!in || fread(expected,1,65536,in)!=65536)exit(71);
        fclose(in);
        events=fopen("events","w");
    }
    unsigned char *seed=expected+(61824-32640)+0x38d;
    int original=!memcmp(m+0x5800,expected+0x5800,97) &&
                 !memcmp(m+0x4c1b,expected+0x4c1b,124) &&
                 !memcmp(m+0x190f,expected+0x190f,108);
    int installed=!memcmp(m+0x4c1b,seed,124) && !memcmp(m+0x190f,seed+124,108)
                  && !memcmp(m+0x5800,seed+232,86);
    if(pos==0x5800)stage++;
    fprintf(events,"%04x %u %d %d %u %u\n",pos,stage,original,installed,m[74],m[0x5860]);
    fflush(events);
}
