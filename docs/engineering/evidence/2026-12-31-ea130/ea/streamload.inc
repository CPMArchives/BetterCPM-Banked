{
 static unsigned long long ticks,start,due,queued,until,peak;
 static unsigned index,period,phase,mode,running,delivered,lost,pending;
 static FILE *tracefile;
 if(!tracefile){tracefile=fopen("load.log","w");setvbuf(tracefile,NULL,_IOLBF,0);}
 cpu_z80.tstates=0;
 while(cpu_z80.tstates<tstates){
   unsigned long long now=ticks+cpu_z80.tstates;
   unsigned map=bankreg[0]+256*bankreg[1],pc=cpu_z80.PC;
   if(map==0x3332 && pc==0x25e7 && !running){
     FILE *a=fopen("arm","r");
     if(a){
       if(fscanf(a,"%u%u%u",&mode,&period,&phase)!=3)abort();
       fclose(a);remove("arm");
       running=1;index=delivered=lost=pending=0;start=now;peak=0;
       due=now+phase;until=due+32*period+150000;
       fprintf(tracefile,"START %u %u %u\n",mode,period,phase);
     }
   }
   if(running){
     if(index<32 && now>=due){
       if(!mode){
         if(acia->status&1){acia->status|=32;lost++;}
         acia->rxchar="rem 123\rrem 456\rrem 789\rrem 000\r"[index];
         acia->status|=1;
         acia_irq_compute(acia);
         poll_irq_nonim2();
         queued=now;pending=1;
       }else if(pending)lost++;
       else{queued=now;pending=1;}
       fprintf(tracefile,"REQ %u %llu %04x %04x %u\n",index,now-start,map,pc,lost);
       index++;due+=period;
     }
     if(pending && mode && !cpu_z80.int_req) Z80INT(&cpu_z80,0x78);
     if(pending && mode && cpu_z80.int_req && cpu_z80.IFF1 && !cpu_z80.defer_int){
       if(cpu_z80.IM!=1)abort();
       if(now-queued>peak)peak=now-queued;
       fprintf(tracefile,"ACK %llu %llu\n",now-start,now-queued);
       delivered++; pending=0;
     }
   }
   int take=running && cpu_z80.int_req && cpu_z80.IFF1 && !cpu_z80.defer_int;
   unsigned vec=0; memcpy(&vec,ramrom+bankreg[0]*16384+56,4);
   unsigned sp=cpu_z80.R1.wr.SP;
   Z80Execute(&cpu_z80);
   if(take)fprintf(tracefile,"ENTRY %04x %04x %04x %08x %04x %u\n",map,pc,sp,vec,cpu_z80.PC,cpu_z80.R1.wr.SP==((sp-2)&65535));
   if(running){
     unsigned long long end=ticks+cpu_z80.tstates;
     if(!mode && pending && !(acia->status&1)){
       if(end-queued>peak)peak=end-queued;
       fprintf(tracefile,"READ %02x %llu %llu\n",acia->rxchar,end-start,end-queued);
       pending=0;delivered++;
     }
     if(end>until){
       fprintf(tracefile,"END %u %u %u %llu\n",delivered,lost,pending,peak);
       running=0;
     }
   }
 }
 ticks+=cpu_z80.tstates;
}
