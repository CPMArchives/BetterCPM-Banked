#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void bc_after(void){}
static void bc_before(void){
    static unsigned trial,live,accepted,steps;
    static FILE *out;
    unsigned char *m=memory[0];
    static const unsigned short entry[]={0x5803,0x5827,0x583f,0x584d};
    if(selbnk || live==2)return;
    if(!live){
        if(PC!=0x1ff8 || m[0x6cef]!=7)return;
        FILE *f=fopen("armed","r");
        if(!f)return;
        fclose(f);
        unsigned char seed[318];
        f=fopen("seed","rb");
        if(!f || fread(seed,1,318,f)!=318 || memcmp(m+0x5800,seed+232,86))exit(81);
        fclose(f);
        live=1;out=fopen("events","w");
    }else{
        if(++steps>50)exit(82);
        if(PC!=0x4c1b && PC!=0x1fff)return;
        unsigned tag=(trial>>8)&255, mirror=trial&255, kind=trial>>16;
        int low=(tag==0 || tag==16 || tag==19);
        int borrow=tag>=128 && tag<=159;
        int claimed=tag>=192 && tag<=223;
        int valid=((tag^mirror)==255) &&
          (kind==0?(low||borrow||claimed):kind==1?low:kind==2?borrow:claimed);
        if(valid!=(PC==0x1fff) || (valid && (A!=tag || SP!=0x7400)) ||
           m[74]!=tag || m[0x5860]!=mirror || m[0x6cef]!=7)exit(83);
        accepted+=valid;
        if(!(++trial&65535)){
            fprintf(out,"%04x 65536 %u\n",entry[kind],accepted);accepted=0;
        }
        if(trial==262144){
            fclose(out);
            FILE *f=fopen("end","w");fprintf(f,"verified\n");fclose(f);
            live=2;m[PC]=0x18;m[PC+1]=0xfe;return;
        }
    }
    steps=0;SP=0x73fe;m[SP]=0xff;m[SP+1]=0x1f;
    m[74]=(trial>>8)&255;m[0x5860]=trial&255;
    PC=entry[trial>>16];
}
