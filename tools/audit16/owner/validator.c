/* Exercise the two assembled V_READY implementations. Stub BDOS output only. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "z80.h"

static byte ram[65536], host[2][8694], input[592], before[592];
static unsigned base, calls;
static byte rd(int p, ushort a) { return ram[a]; }
static void wr(int p, ushort a, byte v) {
    assert((a>=base && a<0x72f4) || (a>=0x3fbd && a<0x3ff6)
           || (a>=0x7000 && a<0x70b0));
    ram[a]=v;
}
static void word(int p,unsigned v) { ram[p]=v; ram[p+1]=v>>8; }
static unsigned run(int version,unsigned cap) {
    base=0x72f4-cap;
    memcpy(ram+0x1e00,host[version],8694);
    memset(ram+0x3fbd,0,57);
    memset(ram+0x72f4,0,12);
    word(0x3fc9,cap); word(0x3fcb,base);
    word(0x72fc,cap); word(0x3fc5,cap);
    memcpy(ram+base,input,cap);
    Z80Context z={0};
    z.memRead=rd; z.memWrite=wr; Z80RESET(&z);
    z.PC=0x360b; z.R1.wr.SP=0x70ae; word(0x70ae,0x1234);
    ram[5]=0xc9;
    unsigned errors=0;
    for(unsigned i=0;z.PC!=0x1234;i++) {
        assert(i<50000);
        if(z.PC==5) { assert(z.R1.br.C==9); errors++; }
        Z80Execute(&z);
    }
    assert(z.R1.wr.SP==0x70b0 && (z.R1.br.F&1)==errors);
    return errors;
}
static void compare(unsigned cap,int expected) {
    unsigned bad=run(0,cap);
    memcpy(before,ram+base,cap);
    assert(run(1,cap)==bad && !memcmp(before,ram+base,cap));
    if(expected>=0) assert(bad==expected);
    if(bad) for(unsigned i=0;i<cap;i++) assert(!ram[base+i]);
    else assert(!memcmp(input,ram+base,cap));
    calls++;
}
int main(int argc,char **argv) {
    assert(argc==3);
    for(int j=0;j<2;j++){
        FILE *f=fopen(argv[j+1],"rb"); assert(f);
        fseek(f,64*512+227*128,SEEK_SET);
        assert(fread(host[j],1,8694,f)==8694); fclose(f);
    }
    compare(0,0);
    for(unsigned cap=2;cap<=580;cap++) {
        memset(input,0,sizeof input); compare(cap,0);
        input[cap-1]=1; compare(cap,1);
    }
    byte records[]={12,0,1,3,'A','O','n','e',1,3,'B','T','w','o'};
    memset(input,0,sizeof input); memcpy(input,records,sizeof records);
    compare(256,0);
    for(int i=0;i<256;i++) for(int bit=1;bit<=128;bit*=2) {
        input[i]^=bit; compare(256,-1); input[i]^=bit;
    }
    printf("%u paired validator cases passed\n",calls);
}
