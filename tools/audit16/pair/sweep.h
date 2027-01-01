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
    static int ordinal,again;
    int active=(m[74]==199 && m[0x5860]==56);
    int inject=0;
    if(!hit && active){
        ordinal++;
        if(mode==8)fprintf(out,"%04x %d %u\n",PC,ordinal,m[0x6cef]);
        if(mode==9 && ordinal==alt)inject=1;
        if(mode==10 && PC==0x633c)inject=1;
    }
    if(mode==10 && hit && !again && PC==pc){again=1;PC=0x4c0f;return;}
    if(inject){
        hit=1;
        fprintf(out,"%04x %d %u\n",PC,ordinal,m[0x6cef]);
        PC=vector;
        return;
    }
    if(hit && (PC==0x6000 || PC==0x1977 || PC==0x4c1d))
        fprintf(out,"%04x 0 %u\n",PC,m[0x6cef]);
    if(PC==0x4c1b || PC==0x1e03 || PC==0x1fff){
        fclose(out);
        FILE *f=fopen("end","w");
        fprintf(f,"%04x %u %u %u %d %d\n",PC,m[0x6cef],m[74],m[0x5860],hit,again);
        fclose(f);
        live=2;m[PC]=0x18;m[PC+1]=0xfe;
    }
}
