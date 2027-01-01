/* Execute linked host moves against an independent whole-table rebuild.
   Prefix and suffix are opaque. This tests byte movement, not syntax. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "z80.h"
static byte ram[65536], want[256];
static const unsigned base=0x71f4;
static unsigned cases, peak;
static byte rd(int p,ushort a) { return ram[a]; }
static void wr(int p,ushort a,byte v) {
    assert((a>=base && a<base+256) || a==0x70ac || a==0x70ad);
    ram[a]=v;
}
static void word(unsigned p,unsigned n) {ram[p]=n;ram[p+1]=n>>8;}
static void check(unsigned left,unsigned old,unsigned len,unsigned tail,unsigned alias) {
    unsigned key=len>10?8:1, value=len?len-key-2:0;
    unsigned slot=base+2+left, used=left+len+tail;
    assert(used<=254 && left+old+tail<=254 && value<=127);
    memset(ram+base,0,256);
    word(base,left+old+tail);
    for(unsigned i=0;i<left+old+tail;i++)ram[base+2+i]=1+i;
    word(0x3fcb,base);word(0x3fd9,slot);
    word(0x3fdf,0x3d77);word(0x3fe1,len?value|alias:256);word(0x3fe3,used);
    ram[0x3fe9]=key;
    memset(ram+0x3fee,'K',key);memset(ram+0x3d77,'v',value);
    memset(want,0,sizeof want);want[0]=used;
    memcpy(want+2,ram+base+2,left);
    if(len){
        want[2+left]=key;want[3+left]=value|alias;
        memset(want+4+left,'K',key);memset(want+4+left+key,'v',value);
    }
    memcpy(want+2+left+len,ram+slot+old,tail);
    Z80Context z={0};
    z.memRead=rd;z.memWrite=wr;Z80RESET(&z);
    z.PC=0x3860;z.R1.wr.SP=0x70ae;word(0x70ae,0x1234);
    z.R1.wr.HL=slot+old;z.R1.wr.DE=slot+len;z.R1.wr.BC=tail;
    for(unsigned i=0;z.PC!=0x1234;i++){
        assert(i<3000 && !z.IFF1 && z.PC>=0x3860 && z.PC<0x3990);
        Z80Execute(&z);
    }
    assert(!memcmp(want,ram+base,256) && (z.R1.br.F&1));
    if(z.tstates>peak)peak=z.tstates;
    cases++;
}
int main(int argc,char **argv) {
    assert(argc==2);
    FILE *f=fopen(argv[1],"rb"); assert(f);
    fseek(f,64*512+227*128,SEEK_SET);
    assert(fread(ram+0x1e00,1,8694,f)==8694);fclose(f);
    for(unsigned i=0;i<=137;i++)for(unsigned j=0;j<=137;j++){
        if((i && i<3)||(j && j<3))continue;
        unsigned room=254-(i>j?i:j);
        check(0,i,j,room,0);check(room,i,j,0,128);
        check(room/3,i,j,room/3,0);check(1,i,j,1,128);
    }
    printf("%u moves passed, longest sampled splice %u T-states\n",cases,peak);
}
