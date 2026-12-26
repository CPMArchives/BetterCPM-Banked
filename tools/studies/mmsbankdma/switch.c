/* Extra operations only while the isolated driver runs in private bank 4. */
static unsigned span=128;
static unsigned long long volume;
static void countout(BYTE n){
 if(ready!=4){ready=0;return;}
 span=(n?n:256)*128;
 ready=5;
}
static void blockout(BYTE op){
 if(selbnk!=4){startdma(op);return;}
 unsigned len=ready==5?span:128;
 unsigned valid=ready==4 || ready==5;
 ready=0;dmaresult=1;
 unsigned bank=256+(unit>>8),off=(unit&255)*128;
 unsigned peer=local<0x9000?1:0,pos=local;
 if(op==2){peer=256+(local>>8);pos=(local&255)*128;}
 if(!valid || op>2 || wp_common || segsize!=0x9000 || off+len>32768 ||
   (op==2 ? (pos+len>32768 || peer==bank) :
    (pos<0x100 || pos+len>(peer?0x9000:0xfd00))) ||
   !memory[bank] || !memory[peer]){rejected++;return;}
 BYTE *p=memory[bank]+off,*q=memory[peer]+pos;
 unsigned long long start=now_ns();
 if(op==1)memcpy(p,q,len);else memcpy(q,p,len);
 ns+=now_ns()-start;
 unsigned cost=getenv("SLOW_DMA")?6*len:0;
 T+=cost;charge+=cost;volume+=len;moves++;dmaresult=0;
}
/* Host fixture outside timed intervals. Verify every byte after each leg. */
#include <assert.h>
#ifdef NDEBUG
#error This study requires assertions
#endif
static BYTE original[0xfc00],guard[1024],image[2][0xfc00];
static void active_image(BYTE *a,int write){
 if(write){
  memcpy(memory[1]+256,a,0x8f00);
  memcpy(memory[0]+0x9000,a+0x8f00,0x6d00);
 }else{
  memcpy(a,memory[1]+256,0x8f00);
  memcpy(a+0x8f00,memory[0]+0x9000,0x6d00);
 }
}
static void check_case(unsigned id){
 if(id<220 || id>229)return;
 assert(selbnk==4 && segsize==0x9000);
 if(id==220){
  active_image(original,0);
  memcpy(guard,memory[1],256);
  memcpy(guard+256,memory[0]+0xfd00,768);
  unsigned x=0x9e3779b9u;
  for(unsigned k=0;k<2;k++)for(unsigned j=0;j<0xfc00;j++){
   x^=x<<13;x^=x>>17;x^=x<<5;image[k][j]=(BYTE)x;
  }
  active_image(image[0],1);
  for(int i=256;i<264;i++)memset(memory[i],0xcd,32768);
  memcpy(memory[259],image[1],32768);
  memcpy(memory[260],image[1]+32768,3840);
  memcpy(memory[261],image[1]+36608,27904);
  memcpy(memory[262],image[0],32768);
 }
 if(id==222)assert(!memcmp(memory[263],image[0],32768));
 if(id==224 || id==226 || id==228){
  unsigned n=id==224?1:0;
  assert(!memcmp(memory[1]+256,image[n],0x8f00));
  assert(!memcmp(memory[0]+0x9000,image[n]+0x8f00,0x6d00));
  for(int k=0;k<2;k++){
   int b=256+k*3;
   assert(!memcmp(memory[b],image[k],32768));
   assert(!memcmp(memory[b+1],image[k]+32768,3840));
   assert(!memcmp(memory[b+2],image[k]+36608,27904));
   for(int j=3840;j<32768;j++)assert(memory[b+1][j]==0xcd);
   for(int j=27904;j<32768;j++)assert(memory[b+2][j]==0xcd);
  }
  if(id==224){
   for(unsigned j=0;j<0xfc00;j++)image[1][j]^=0xa7;
   active_image(image[1],1);
  }
 }
 assert(!memcmp(guard,memory[1],256));
 assert(!memcmp(guard+256,memory[0]+0xfd00,768));
 if(id==229)active_image(original,1);
}
