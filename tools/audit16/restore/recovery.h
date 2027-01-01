#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void bc_after(void){}
static void bc_before(void){
    static int live,hit,point,again,second,vector,variant,owner,started;
    static FILE *out;
    unsigned char *m=memory[0];
    if(selbnk || live==2)return;
    if(!live && PC==0x1ff8){
        FILE *f=fopen("armed","r");
        if(!f)return;
        fclose(f);
        owner=atoi(getenv("OWNER"));
        if(m[0x6cef]!=owner)return;
        if(!owner && !started++){return;}
        live=1;
        point=strtol(getenv("POINT"),0,16);
        vector=strtol(getenv("VECTOR"),0,16);
        second=strtol(getenv("SECOND"),0,16);
        variant=atoi(getenv("VARIANT"));
        if(m[0x4c2b]!=0x20 || m[0x4c2c]!=0x5f || m[0x633c]!=0x32)exit(71);
        {
            unsigned char code[134];
            f=fopen("recover","rb");
            if(!f || fread(code,1,134,f)!=134 || fgetc(f)!=EOF)exit(72);
            fclose(f);
            if(memcmp(m+0x4c1b,code,134))exit(73);

        }
        out=fopen("events","w");
    }
    if(!live)return;
    if(variant==6 && PC==0x4c64){PC=0x4c0f;return;}
    int inject=!hit && PC==point && m[74]==(192+owner);
    int reinject=hit && !again && second && PC==second;
    if((!hit && m[74]==192+owner) || inject || reinject || PC==0x1ff8 || PC==0x6000 || PC==0x4c1d ||
       PC==0x4c1b || PC==0x633c || PC==0x633f || PC==0x4c83 ||
       PC==0x4c9b || PC==0x4c9e || PC==0x4c8c || PC==0x4c73 ||
       PC==0x4c70 || PC==0x4c33 || PC==0x1fff || PC==0x1e03){
        fprintf(out,"%04x %u %u %u %u %u\n",PC,C,A,m[0x6cef],m[74],inject+2*reinject);
    }
    if(inject || reinject){
        if(inject){
            hit=1;
            if(variant==2)m[0x6cef]=5;
            if(variant==3)m[74]=0xe7;
            if(variant==4)memset(m+0x1e00,0x76,0x2200);
            if(variant==5)m[74]=0xc6;
        }else again=1;
        PC=reinject?0x4c0f:vector;
        return;
    }
    if(PC==0x4c1b || PC==0x1e03 || PC==0x1fff || (hit && PC>=0x1e00 && PC<0x4000)){
        fclose(out);
        FILE *f=fopen("end","w");
        fprintf(f,"%04x %u %u %d %d\n",PC,m[0x6cef],m[74],hit,again);
        fclose(f);
        live=2;m[PC]=0x18;m[PC+1]=0xfe;
    }
}
