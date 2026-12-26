/* Request at the first eligible encounter of each PC and stack depth per
   COPY/FILL class. Leave interrupt acceptance to the guest CPU core. */
static FILE *logirq;
static unsigned char hit[2][68][65536];
static unsigned active, armed, serial, ip, before, low;
#ifdef PROBE_CP
#define TOP 0x20f7
#define REQUEST() int_timer(0)
#else
#define TOP 0x20ff
#define REQUEST() Z80INT(&cpu_z80,255)
#endif
static void observe(unsigned pc,unsigned sp,int blocked){
 if(!active)return;
 if(armed){
    if(sp<low)low=sp;
    return;
 }
 unsigned depth;
 if(sp<=TOP && sp>=TOP-16)depth=TOP-sp;
 else if(sp<=0xfd80 && sp>=0xfd50)depth=18+0xfd80-sp;
 else {
    if(!blocked){fprintf(logirq,"unexpected %04x %04x\n",pc,sp);fflush(logirq);}
    return;
 }
 if(blocked)return;
 if(hit[active==185][depth][pc])return;
 hit[active==185][depth][pc]=1;
 armed=1;ip=pc;before=low=sp;
 REQUEST();
}
static void probe(unsigned id,unsigned long long now){
 (void)now;
 if(id==183 || id==185){
    if(!logirq)logirq=fopen("events","w");
    active=id; serial++;
    fprintf(logirq,"op %u %u\n",serial,id);
 }else if(id==188){
    if(!armed){fprintf(logirq,"unexpected ack\n");return;}
    fprintf(logirq,"irq %u %04x %04x %04x\n",serial,ip,before,low);
    armed=0;
 }else if(id==199){fprintf(logirq,"changed %u\n",serial);}
 else if(active && (id==181 || id==active+1)){
    fprintf(logirq,"end %u %u\n",serial,armed);fflush(logirq);active=0;
 }
}
