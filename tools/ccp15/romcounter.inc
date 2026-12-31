/* Replace the one call to Z80ExecuteTStates in private rc2014.c only.
   Preserve the core loop, including resetting tstates on every slice. */
{
    static FILE *out;
    static unsigned changes,started,enabled,irq,loop,edit,old;
    static unsigned long long total,begin,last,longest;
    if(!out) {
        out=fopen("counter.log","w");
        if(!out) exit(86);
    }
    cpu_z80.tstates=0;
    while(cpu_z80.tstates<tstates) {
        unsigned pc=cpu_z80.PC,sp=cpu_z80.R1.wr.SP;
        unsigned map=(bankreg[1]<<8)|bankreg[0];
        unsigned accept=cpu_z80.IFF1 && !cpu_z80.defer_int;
        if(map==0x3332 && pc==0x25e7) {
            last=begin=total+cpu_z80.tstates;
            longest=0;
            old=map;
            started=1;
            changes=0;
        }
        unsigned long long now=total+cpu_z80.tstates;
        if(started && now-last>longest) longest=now-last;
        if(accept) last=now;
        if(started && old!=map) {old=map;changes++;}
        if(bankreg[0]==54 && pc>=0x3200 && pc<0x5200) {
            if(accept) enabled++;
            if(accept && cpu_z80.int_req) irq++;
            if(sp>0x2e50 && sp<=0x2eb0 && loop<0x2eb0-sp) loop=0x2eb0-sp;
            if(sp>=0x2e00 && sp<0x2e50 && edit<0x2e50-sp) edit=0x2e50-sp;
        }
        if(started && map==0x3332 && pc==0x4994) {
            fprintf(out,"%llu %u %u %u %u %u %llu\n",
                    total+cpu_z80.tstates-begin,changes,enabled,irq,loop,edit,longest);
            fflush(out);
            started=0;
        }
        Z80Execute(&cpu_z80);
    }
    total+=cpu_z80.tstates;
}
