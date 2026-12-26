static unsigned active,pending,drain;
static unsigned long long epoch,due;
static FILE *events;
static unsigned long long last_open,longest;
static void sample_mask(unsigned long long now,int blocked){
 if(!active)return;
 if(!blocked)last_open=now;
 else if(now>=last_open && now-last_open>longest)longest=now-last_open;
}
#ifndef PROBE_CP
void sample_rc(unsigned dt,int blocked){sample_mask(total+dt,blocked);}
#endif
static void event(unsigned long long now){
 if(!active)return;
 if(!drain && !pending && now>=due){
    pending=1;
#ifdef PROBE_CP
    int_timer(0);
#endif
 }
#ifndef PROBE_CP
 if(pending)Z80INT(&cpu_z80,255);
#endif
}
static void probe(unsigned id,unsigned long long now){
 if(id==185||id==183){
    if(!events)events=fopen("events","w");
    drain=0;active=id;last_open=epoch=now;longest=0;due=now+8192;pending=0;
 }
 if(!active)return;
 if(id==181)drain=1;
 if(id==188 && pending){
    fprintf(events,"ack %u %llu %llu\n",active,now-epoch,now-due);
    pending=0;due+=8192;
 }
 if(id==active+1){
    fprintf(events,"end %u %llu %u %llu\n",active,now-epoch,pending,longest);
    fflush(events);active=pending=0;
 }
}
