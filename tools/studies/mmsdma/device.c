/* One synchronous 128-byte transfer. No changes to the CPU mapping. */
#include <time.h>
static unsigned long long now_ns(void){
#ifdef __APPLE__
 return clock_gettime_nsec_np(CLOCK_UPTIME_RAW);
#else
 struct timespec t;
 clock_gettime(CLOCK_MONOTONIC,&t);
 return t.tv_sec*1000000000ULL+t.tv_nsec;
#endif
}
static unsigned unit,local,ready,dmaresult=1;
static unsigned long long moves,ns,charge,rejected;
static void unitlo(BYTE x){unit=x;ready=1;}
static void unithi(BYTE x){unit|=(unsigned)x<<8;ready=ready==1?2:0;}
static void loclo(BYTE x){local=x;ready=ready==2?3:0;}
static void lochi(BYTE x){local|=(unsigned)x<<8;ready=ready==3?4:0;}
static BYTE read_dma(void){return dmaresult;}
static void startdma(BYTE cmd){
 unsigned valid=ready==4;
 ready=0;dmaresult=1;
 unsigned page=256+((unit>>8)&(getenv("MMS_ALIAS")?127:255));
 unsigned off=(unit&255)*128;
 unsigned common=local>=0xb000 && local<=0xbf80;
 if(!valid || cmd>1 || segsize!=0x9000 || selbnk!=0 || wp_common ||
    !memory[page] || !memory[3] || (!common && local!=0xba5)){
  rejected++;return;
 }
 BYTE *p=memory[page]+off,*q=memory[common?0:3]+local;
 unsigned long long start=now_ns();
 if(cmd)memcpy(p,q,128);else memcpy(q,p,128);
 ns+=now_ns()-start;
 if(!common)for(unsigned i=0;i<128;i++)audit(local+i,!cmd);
 unsigned cost=getenv("SLOW_DMA")?768:0;
 T+=cost;charge+=cost;moves++;dmaresult=0;
}
static void dma_mark(unsigned id){
 static FILE *f;
 static unsigned long long last;
 unsigned long long stamp=now_ns();
 if(!f)f=fopen("dma","w");
 fprintf(f,"%u %llu %llu %llu %llu %llu\n",id,moves,charge,ns,rejected,stamp-last);
 fflush(f);last=now_ns();moves=charge=ns=rejected=0;
}
