#include <fcntl.h>
#include <unistd.h>
#include <stdlib.h>
static unsigned phase,active,seq[2],period,count,ntick,over;
static unsigned long long epoch,clocknow;
static FILE *logio;
static int tx=-1,rx;
static void event(unsigned long long now){
 if(!active)return;
 unsigned long long dt=now-epoch;
 if(period&&count<16 && dt>=40000+period*count){
   char c='A'+count++;
   if(write(tx,&c,1)!=1||read(rx,&c,1)!=1)abort();
   fprintf(logio,"send %llu\n",dt);
 }
#ifdef PROBE_CP
 if(getenv("BRIDGETICK") && dt>=73720ull*(ntick+1)){
    ntick++;int_timer(0);
 }
#endif
}
static void probe(unsigned id,unsigned long long now){
 if(id==183||id==185){
    if(tx<0){tx=open("tx",O_WRONLY);rx=open("rx",O_RDONLY);logio=fopen("events","w");}
    unsigned i=seq[id==185]++;
    phase=id;epoch=now;active=1;count=ntick=over=0;
    period=i==0?640:i==1?7680:i==2?73720:0;
    if(getenv("QUIET"))period=0;
    fprintf(logio,"op %u %u %u\n",phase,i,period);
 }
 if(!phase)return;
 if(id==phase+1){active=0;fprintf(logio,"end %llu %u %u\n",now-epoch,over,ntick);}
 if(id>=65&&id<=80)fprintf(logio,"got %u %llu\n",id,now-epoch);
 if(id==188)fprintf(logio,"take %llu\n",now-epoch);
 if(id==187){phase=active=0;fflush(logio);}
}
#ifndef PROBE_CP
void arrival(unsigned c,unsigned ov){if(phase){if(ov)over++;fprintf(logio,"rx %u %llu\n",c,total+cpu_z80.tstates-epoch);}}
void removal(unsigned c){if(phase)fprintf(logio,"read %u %llu\n",c,total+cpu_z80.tstates-epoch);}
#endif
