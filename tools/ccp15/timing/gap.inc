{
 static unsigned long long ticks,begin,prev,peak,first,tail;
 static unsigned live,ready,edges,prior,masked,requests;
 static unsigned long long whole,active_tail;
 static FILE *f;
 if(!f) f=fopen("counter.log","w");
 cpu_z80.tstates=0;
 while(cpu_z80.tstates<tstates){
   unsigned map=bankreg[0]+256*bankreg[1], pc=cpu_z80.PC;
   unsigned long long now=ticks+cpu_z80.tstates;
   int eligible=cpu_z80.IFF1 && !cpu_z80.defer_int;
   if (eligible) {
      if((live || active_tail) && now-prev>whole)whole=now-prev;
      if(active_tail){fprintf(f,"G %llu %llu %llu\n",whole,now-prev,now-active_tail);fflush(f);active_tail=0;}
      if(tail){fprintf(f,"E %llu %llu\n",now-tail,now-first);fflush(f);tail=0;}
      prev=now;
   }
   if(map==0x3332 && pc==0x25e7){
      whole=0;live=1;begin=now;first=prev;peak=ready=edges=masked=requests=0;prior=map;
   }
   if(live){
     if(prior!=map){edges++;prior=map;}
     if(eligible)ready++; else masked++;
     if(cpu_z80.int_req)requests++;
     unsigned long long gap=now-(prev<begin?begin:prev);
     if(gap>peak)peak=gap;
     if(map==0x3332 && pc==0x4994){
       fprintf(f,"D %llu %u %u %u %u %llu %llu\n",now-begin,edges,ready,masked,requests,peak,begin-first);fflush(f);
       live=0;active_tail=now;if(!ready)tail=now;
     }
   }
   Z80Execute(&cpu_z80);
 }
 ticks+=cpu_z80.tstates;
}
