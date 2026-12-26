#include <stdio.h>
static unsigned long long reads, writes, ticks;
static unsigned lo=65535,hi;
void audit(unsigned a,unsigned w){
 if(a<4096||a>=7680)return;
 if(w)writes++;else reads++;
 if(a<lo)lo=a;
 if(a>hi)hi=a;
}
static void mark(unsigned id,unsigned long long now){
 static FILE *out;
 if(!out)out=fopen("watch","w");
 fprintf(out,"%u %llu %llu %llu %04x %04x\n",id,now-ticks,reads,writes,lo,hi);
 fflush(out);
 ticks=now;reads=writes=hi=0;lo=65535;
}
