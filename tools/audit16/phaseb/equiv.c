/* Execute the actual guest block engine. Stub STATUS for arithmetic tests. */
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "z80.h"
static byte ram[65536];
static int shared;
static unsigned start;
static byte rd(int p,ushort a){return ram[a];}
static void wr(int p,ushort a,byte v){assert(a>=0x7000 && a<0x7100);ram[a]=v;}
static unsigned crc(unsigned h,unsigned x){
 h ^= x<<8;
 for(unsigned i=0;i<8;i++)h=((h<<1)^((h&32768)?0x1021:0))&65535;
 return h;
}
static void test(unsigned h,unsigned n,unsigned input){
 Z80Context z={0};z.memRead=rd;z.memWrite=wr;Z80RESET(&z);
 z.PC=n?start:start+10;z.R1.br.A=input; z.R1.wr.HL=h;z.R1.wr.DE=0x9000;z.R1.wr.BC=n?n:256;
 z.R1.wr.IX=0x1234;z.R1.wr.IY=0x89ab;z.R1.wr.SP=0x70fe;
 ram[0x70fe]=0x34;ram[0x70ff]=0x12;ram[0x7806]=0xc9;
 ram[0x9000]=input;
 unsigned t=0;
 while(z.PC!=0x1234){assert(++t<100000);Z80Execute(&z);}
 if(!n)h=crc(h,input);
 for(unsigned i=0;i<n;i++)h=crc(h,ram[0x9000+i]);
 assert(z.R1.wr.SP==0x7100 && h==z.R1.wr.HL && z.R1.wr.DE==0x9000+n && !z.R1.wr.BC);
 assert(z.R1.wr.IX==0x1234 && z.R1.wr.IY==0x89ab);
}
int main(int argc,char **argv){
 assert(argc==3);shared=!strcmp(argv[2],"unified");start=shared?0x3c3f:0x2636;
 FILE*f=fopen(argv[1],"rb");assert(f);fseek(f,32768+227*128+start-0x1e00,SEEK_SET);
 assert(fread(ram+start,1,82,f)==82);fclose(f);
 for(int i=0;i<2048;i++)ram[0x9000+i]=(i*73+i/23)&255;
 for(unsigned i=0;i<65536;i++)test(i,128,0);
 for(unsigned i=0;i<256;i++)test(65535,2048,i);
 if(shared){
  for(unsigned i=0;i<65536;i++)test(i,0,0);
  for(unsigned i=1;i<=2048;i++)test((i*37)&65535,i,i&255);
  puts("65536 byte-fold seeds and all lengths 1..2048 passed");
 }
 puts("65536 record seeds and 256 overlay first bytes passed");
}
