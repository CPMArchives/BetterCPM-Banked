#include <fcntl.h>
#include <unistd.h>
#include <stdlib.h>
static unsigned phase,active,pending,nrx,nticks;
static unsigned long long epoch;
static FILE *logio;
static int tx=-1,rx;
static void event(unsigned long long now){
 if(!active)return;
 unsigned long long dt=now-epoch;
 if(nrx<(phase%2?16:1) && dt>=40000+640*(1+nrx)){
    char c='A'+nrx++;
    if(write(tx,&c,1)!=1||read(rx,&c,1)!=1)abort();
    fprintf(logio,"send %llu\n",dt);
 }
 if(dt>=73720*(nticks+1)){
    nticks++;pending=1;
    fprintf(logio,"tick %llu\n",dt);
#ifdef PROBE_CP
    int_timer(0);
#endif
 }
#ifndef PROBE_CP
 if(pending)Z80INT(&cpu_z80,255);
#endif
}
static void probe(unsigned id,unsigned long long now){
 if(id>=180&&id<=185){
    if(tx<0){
       tx=open("tx",O_WRONLY);rx=open("rx",O_RDONLY);
       logio=fopen("events","w");
    }
    epoch=now;phase=id;active=1;pending=nrx=nticks=0;
 }
 if(!phase)return;
 if(id==186)active=0;
 if(id==188){if(!pending)id=190;pending=0;}
 if(now-epoch>9000000)abort();
 fprintf(logio,"%u %llu\n",id,now-epoch);
 if(id==187){phase=0;fflush(logio);}
}
