#include <stdio.h>
#include <stdlib.h>
static void bc_after(void){}
static void bc_before(void){
    static int writing,live,hit,op,target,entry,repeat;
    unsigned char *m=memory[0];
    if(selbnk || live==2)return;
    if(!live && m[0x6cef]==7 && (PC==0x1ff8 || PC==0x1f93 || PC==0x1fb2)){
        entry=strtol(getenv("ENTRY"),0,16);
        if(PC!=entry)return;
        FILE *armed=fopen("armed","r");
        if(!armed)return;
        fclose(armed);
        live=1;
        op=C;
        target=strtol(getenv("POINT"),0,16);
    }
    if(!live)return;
    if(PC==0x5836 || PC==0x6c70 || PC==0x6ce2 || PC==0x62a || PC==0x627 ||
       (PC>=0x4c1b && PC<0x4c97) || (PC>=0x192b && PC<=0x1937) ||
       PC==0x4c03 || PC==0x4c0f || PC==0xf84 || PC==0x6000 || PC==0 ||
       PC==entry || PC==0x1fff || PC==0x1e03 || PC==0x1f96 || PC==0x1fb5){
        FILE *f=fopen("events","a");
        fprintf(f,"%04x %u %u %u %u %u %u %u\n",PC,op,C,A,m[0x6cef],m[74],m[0x48fb],m[0x1895]);
        fclose(f);
    }
    if(PC==0x62a)writing=1;
    if(!hit && (target==0x6c70 || (target==0x6c71 && writing)) && PC==0x6c70){
        hit=1;A=1;
    }else if(!hit && target==0xff00 && PC==0x4c67){
        hit=1;A=255;
    }else if(!hit && ((target>=0x4c00 && target<0x4d00) || (target==0x5836 && m[74]==op)) && PC==target){
        hit=1;
        PC=strtol(getenv("VECTOR"),0,16);
        if(getenv("ABSENT"))for(int i=0x1e00;i<0x4000;i++)m[i]=0x76;
    }else if(hit && !repeat && PC==0x4c78 && getenv("REPEAT")){
        repeat=1;PC=0x4c0f;
    }
    if(PC==0x1e03 || PC==0x4c1b || PC==0x1fff || PC==0x1f96 || PC==0x1fb5 ||
       (hit && PC>=0x1e00 && PC<0x4000)){
        if((m[74]^m[0x5860])!=255)exit(83);
        FILE *f=fopen("end","w");
        fprintf(f,"%04x %u %u %d %d\n",PC,m[0x6cef],m[74],hit,repeat);
        fclose(f);
        live=2;m[PC]=0x18;m[PC+1]=0xfe;
    }
}
