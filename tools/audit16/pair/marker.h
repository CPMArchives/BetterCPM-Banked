#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void bc_after(void){}
static void bc_before(void){
    static int live,hit,owner,mode,started,alt,pc,vector;
    static FILE *out;
    unsigned char *m=memory[0];
    if(selbnk || live==2)return;
    if(!live && PC==0x1ff8){
        FILE *f=fopen("armed","r");
        if(!f)return;
        fclose(f);
        owner=atoi(getenv("OWNER"));
        if(m[0x6cef]!=owner)return;
        if(!owner && !started++)return;
        live=1;
        mode=atoi(getenv("MODE"));alt=atoi(getenv("ALT"));
        pc=strtol(getenv("POINT"),0,16);
        vector=strtol(getenv("VECTOR"),0,16);
        unsigned char expected[318];
        f=fopen("seed","rb");
        if(!f || fread(expected,1,sizeof expected,f)!=sizeof expected ||
           memcmp(m+0x4c1b,expected,124) || memcmp(m+0x190f,expected+124,108) ||
           memcmp(m+0x5800,expected+232,86))exit(71);
        fclose(f);
        out=fopen("events","w");
    }
    if(!live)return;
    static int split;
    if(PC==0x5832)split++;
    int inject=(pc!=0x5832 || split==alt) && !hit && pc==PC && (PC!=0x633c || m[74]==192+owner);
    if(inject){
        hit=1;
        if(mode==2 || mode==4)m[74]=(m[74]&224)|alt;
        if(mode==3 || mode==4)m[0x5860]=255^((m[74]&224)|alt);
        if(mode==5)m[0x5860]^=alt;
        if(mode==6)m[74]=alt;
    }
    if(inject || PC==0x1ff8 || PC==0x4c55 || PC==0x4c34 || PC==0x4c78 || PC==0x4c1d || PC==0x4c1b ||
       PC==0x580b || PC==0x6000 || PC==0x633c || PC==0x1977 || PC==0x5832 || PC==0x5836 ||
       PC==0x4c90 || PC==0x1fff || PC==0x1e03){
        fprintf(out,"%04x %u %u %u %u %u %d\n",PC,C,A,m[0x6cef],m[74],m[0x5860],inject);
    }
    if(inject && vector){PC=vector;return;}
    if(PC==0x4c1b || PC==0x1e03 || PC==0x1fff){
        fclose(out);
        FILE *f=fopen("end","w");
        fprintf(f,"%04x %u %u %d\n",PC,m[0x6cef],m[74],hit);
        fclose(f);
        live=2;m[PC]=0x18;m[PC+1]=0xfe;
    }
}
