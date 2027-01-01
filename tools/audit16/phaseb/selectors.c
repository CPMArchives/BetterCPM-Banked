/* Compare executed RomWBW private selector interfaces. Stub only the host gate
   and allocation invalidation. No disks, timers or firmware run here. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "z80.h"
static byte ram[65536],code[2][768];
static byte rd(int p,ushort a){return ram[a];}
static void wr(int p,ushort a,byte v){ram[a]=v;}
struct result {
 unsigned calls,flushes,value,flags;
 byte selectors[16],types[32],bindings[1280],mask[2],cache;
};
static struct result run(int v,int init,int drive,int op,int err){
 memset(ram,0x55,sizeof ram);
 memcpy(ram+0x7800,code[v],768);
 ram[0x7b20]=ram[0xfdca]=0xc9;
 ram[0x7200]=0x34;ram[0x7201]=0x12;
 ram[v?0x7ab5:0x7ad6]=1;
 Z80Context z={0};z.memRead=rd;z.memWrite=wr;Z80RESET(&z);
 z.PC=init?0x781f:0x7824;
 z.R1.wr.SP=0x7200;z.R1.wr.HL=0x45f0;
 z.R1.wr.IX=0x2345;z.R1.wr.IY=0xba98;
 z.R1.wr.DE=drive*256+op;
 struct result x={0};
 for(unsigned i=0;z.PC!=0x1234;i++){
  assert(i<20000);
  if(z.PC==0x7b20)x.flushes++;
  if(z.PC==0xfdca){
   unsigned d=z.R1.br.C;
   assert(d<16);
   x.calls++;
   ram[0x9400]=d%5;ram[0x9401]=d+8;ram[0x9402]=d%3;
   memset(ram+0x9490,d+1,64);
   z.R1.br.C=err;
  }
  Z80Execute(&z);
 }
 assert(z.R1.wr.SP==0x7202 && z.R1.wr.IX==0x2345 && z.R1.wr.IY==0xba98);
 x.value=z.R1.br.A;x.flags=z.R1.br.F;
 if(!init)assert(z.R1.wr.HL==x.value);
 memcpy(x.selectors,ram+0x45f0,16);memcpy(x.types,ram+0x7b00,32);
 memcpy(x.bindings,ram+0x5000,1280);memcpy(x.mask,ram+0x7afc,2);
 x.cache=ram[v?0x7ab5:0x7ad6];
 return x;
}
/* Stop before firmware. Exercise 0, 1 and 16 online slots, including
   the reserved-track boundary, MD1 refusal and all 256 slot bytes. */
static unsigned sector(int v,unsigned online,unsigned slot,int write,int high,int kind){
 memcpy(ram+0x7800,code[v],768);
 ram[0x7822]=slot;
 ram[v?0x79ed:0x79f1]=online;
 ram[0x7200]=0x34;ram[0x7201]=0x12;
 Z80Context z={0};z.memRead=rd;z.memWrite=wr;Z80RESET(&z);
 z.PC=0x780c;z.R1.wr.SP=0x7200;z.R1.wr.HL=0x7c00;
 z.R1.wr.DE=high?256:255;z.R1.br.A=write;
 int gates=0;
 for(unsigned i=0;i<300;i++){
  if(z.PC==0x1234){
   assert(z.R1.br.A==1 && z.R1.wr.SP==0x7202);
   return gates;
  }
  if(z.PC==(v?0x79a9:0x79ad)){
   assert(z.R1.br.B==0x12 && gates==1);
   return 2;
  }
  if(z.PC==0xfdca){
   assert(!gates && z.R1.br.B==10 && z.R1.br.C==slot);
   gates++;
   ram[0xfdca]=0xc9;
   z.R1.br.C=kind==0?0:kind==3?9:5;
   z.R1.br.B=kind==1?1:2;
  }
  Z80Execute(&z);
 }
 assert(0);return 0;
}
int main(int argc,char**argv){
 assert(argc==3);
 for(int v=0;v<2;v++){
  FILE*f=fopen(argv[1+v],"rb");assert(f);fseek(f,4096,SEEK_SET);
  assert(fread(code[v],1,768,f)==768);fclose(f);
 }
 unsigned n=0;
 for(int d=0;d<18;d++)for(int op=0;op<(d==17?1:256);op++)for(int err=0;err<2;err++){
  struct result a=run(0,d==17,d,op,err),b=run(1,d==17,d,op,err);
  if(memcmp(&a,&b,sizeof a)){fprintf(stderr,"difference %d %d %d\n",d,op,err);return 1;}
  n++;
 }
 unsigned count=0;
 for(int i=0;i<3;i++)for(int slot=0;slot<256;slot++)
 for(int wr=0;wr<2;wr++)for(int hi=0;hi<2;hi++)for(int kind=0;kind<4;kind++){
  unsigned online=i==2?16:i;
  unsigned expect=(slot>=online||(wr&&!hi))?0:(kind==3||(kind==1&&wr))?1:2;
  for(int v=0;v<2;v++)assert(sector(v,online,slot,wr,hi,kind)==expect);
  count++;
 }
 printf("%u paired sector routing cases passed\n",count);
 printf("%u paired selector cases passed\n",n);
}
