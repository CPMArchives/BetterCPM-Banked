static FILE *outlog;
static unsigned marked, enabled, seen, nirq;
static void init_log(void){
 if(!outlog){outlog=fopen("native","w");setvbuf(outlog,NULL,_IOLBF,0);}
}
#ifdef PROBE_CP
static unsigned polls,reads1;
static void sampleio(int port){
 init_log();
 unsigned count=port?++reads1:++polls;
 if(count<=4 || !(count&(count-1)))fprintf(outlog,"io %d %u timer %u\n",port,count,timer);
}
#else
static unsigned returning,initial,retpc,limit,minsp,altmin,steps,phase,proxy;
#define AT(x) ramrom[(bankreg[(x)>>14]<<14)+((x)&16383)]
#endif
static void observe(unsigned pc,unsigned sp,int blocked){
 if(marked&&!blocked)enabled++;
#ifdef PROBE_CP
 if(!blocked&&int_int){init_log();fprintf(outlog,"interrupt %04x %04x\n",pc,sp);nirq++;}
 if(marked&&!seen && pc==0x2070 && sp==0x20f7){
    seen=1;fprintf(outlog,"mms %04x %04x bank %d timer %d\n",pc,sp,selbnk,timer);
 }
#else
 if(marked&&!seen&&pc==0x2078&&sp==0x20ff){
   seen=1;
   fprintf(outlog,"mms %04x %04x pages %u %u %u %u im %u vector %02x%02x%02x%02x proxy %04x %02x%02x%02x\n",pc,sp,bankreg[0],bankreg[1],bankreg[2],bankreg[3],cpu_z80.IM,AT(56),AT(57),AT(58),AT(59),proxy,AT(proxy),AT(proxy+1),AT(proxy+2));
 }
 if(returning){
   if(pc==retpc&&sp==initial){
      fprintf(outlog,"return %04x %04x low %04x private %04x steps %u\n",pc,sp,minsp,altmin,steps);
      returning=0;
   }else{
      if(steps<150 && limit)fprintf(outlog,"step %04x %04x %02x %u\n",pc,sp,AT(pc),bankreg[0]);
      if(sp==0xff00)phase=1;
      if(sp==initial-4&&phase==1)phase=2;
      if(phase==1){if(sp<altmin)altmin=sp;}
      else if(sp<minsp)minsp=sp;
      if(++steps>5000){fprintf(outlog,"timeout\n");returning=0;}
   }
 }
 if(!blocked&&cpu_z80.int_req&&!cpu_z80.nmi_req){
   init_log();nirq++;
   if(returning)fprintf(outlog,"nested\n");
   returning=1;initial=sp;retpc=pc;steps=phase=0;minsp=sp;altmin=0xff00;
   proxy=AT(57)+256*AT(58);
   limit=(bankreg[0]==50&&nirq<12);
   fprintf(outlog,"interrupt %04x %04x pages %u %u %u %u im %u vector %02x%02x%02x%02x proxy %04x %02x%02x%02x acia %d\n",pc,sp,bankreg[0],bankreg[1],bankreg[2],bankreg[3],cpu_z80.IM,AT(56),AT(57),AT(58),AT(59),proxy,AT(proxy),AT(proxy+1),AT(proxy+2),!!(live_nonim2&IRQM_ACIA));
 }
#endif
}
static void probe(unsigned id,unsigned long long now){
 (void)now;
 init_log();
 if(id==183||id==185){marked=id;enabled=seen=0;}
 else if(marked&&id==marked+1){fprintf(outlog,"bulk %u open %u seen %u irqtotal %u\n",marked,enabled,seen,nirq);marked=0;}
 else if(id==201||id==202||id==205)fprintf(outlog,"marker %u irqtotal %u\n",id,nirq);
}
