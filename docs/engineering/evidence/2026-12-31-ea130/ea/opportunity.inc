{
 static FILE *f;
 static int armed,active;
 static unsigned long long clock,start,elapsed;
 static unsigned due[2],period[2]={73720,14744},next[2],done[2],lost[2],wait[2],worst[2];
 if(!f){f=fopen("passive","w");setvbuf(f,NULL,_IOLBF,0);}
 cpu_z80.tstates=0;
 while(cpu_z80.tstates<tstates){
   unsigned long long now=clock+cpu_z80.tstates;
   if(!armed && bankreg[0]==50 && bankreg[1]==51 && cpu_z80.PC==0x25e7 && !access("arm",F_OK)){
    armed=active=1;start=now;
   }
   if(active){
    elapsed=now-start;
    for(int i=0;i<2;i++){
     if(elapsed>=due[i] && due[i]<150978560){
      if(wait[i])lost[i]++; else {wait[i]=1;next[i]=due[i];}
      due[i]+=period[i];
     }
     if(wait[i] && cpu_z80.IFF1 && !cpu_z80.defer_int){
      unsigned delay=elapsed-next[i];
      if(delay>worst[i])worst[i]=delay;
      fprintf(f,"OP %u %u %u %u %04x %04x\n",i,next[i],delay,lost[i],bankreg[0]+256*bankreg[1],cpu_z80.PC);
      done[i]++;wait[i]=0;
     }
    }
    if(elapsed>=150978560 && !wait[0] && !wait[1]){
     for(int i=0;i<2;i++) fprintf(f,"TOTAL %u %u %u %u\n",period[i],done[i],lost[i],worst[i]);
     active=0;
    }
   }
   Z80Execute(&cpu_z80);
 }
 clock+=cpu_z80.tstates;
}
