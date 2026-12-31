{
 static unsigned sp0,pc0,addr,before,active,dispatch,presented;
 if(!logctc) {logctc=fopen("ctc.log","w"); if(!logctc)abort();}
 cpu_z80.tstates=0;
 while(cpu_z80.tstates<tstates){
   unsigned pc=cpu_z80.PC, map=bankreg[0]+256*bankreg[1];
   if(map==0x3332 && pc==0x25e7) dispatch=1;
   if(map==0x3332 && pc==0x4994) dispatch=0;
   if(dispatch!=ctc_dispatch && (ctc[3].ctrl & CTC_IRQ))
       fprintf(logctc,"D %llu %u\n",cycles+cpu_z80.tstates,dispatch);
   ctc_dispatch=dispatch;
   if(!(ctc_irqmask&8))presented=0;
   if(!presented && cpu_z80.int_req && live_irq==IRQ_CTC+3 && (ctc_irqmask&8)){
      fprintf(logctc,"P %llu\n",cycles+cpu_z80.tstates);
      presented=1;
   }
   int enter=cpu_z80.int_req && cpu_z80.IFF1 && !cpu_z80.defer_int &&
             live_irq==IRQ_CTC+3;
   if(enter){
     if(!presented || active || cpu_z80.IM!=2 || cpu_z80.int_vector!=6)abort();
     pc0=pc;sp0=cpu_z80.R1.wr.SP;addr=(cpu_z80.I<<8)+1;
     before=do_mem_read(addr,1);
     active=1;acked=0;
   }
   Z80Execute(&cpu_z80);
   if(enter){
     unsigned isr=do_mem_read(addr+5,1)+256*do_mem_read(addr+6,1);
     if(cpu_z80.PC!=isr || cpu_z80.R1.wr.SP!=sp0-2)abort();
     fprintf(logctc,"I %llu %04x %04x %04x %u %u\n",cycles+cpu_z80.tstates,isr,pc0,map,before,dispatch);
   }
   if(active && acked){
     unsigned after=do_mem_read(addr,1);
     if((ctc_irqmask&8) || cpu_z80.PC!=pc0 || cpu_z80.R1.wr.SP!=sp0 || after!=((before+1)&255))abort();
     fprintf(logctc,"C %llu %u\n",cycles+cpu_z80.tstates,after);
     active=acked=presented=0;
   }
 }
 cycles+=cpu_z80.tstates;
}
