{
 static unsigned long long base,last,begin,largest,at,editor;
 static unsigned q0,q1,q2,q3,prpc,prmap; static unsigned state,seen,elig,samples,stub,stack,lo,ledit,lloop,hi,bad,oldvec,cmds;
 static FILE *log;
 if(!log) log=fopen("counter.log","w");
 cpu_z80.tstates=0;
 while(cpu_z80.tstates<tstates){
  unsigned long long t=base+cpu_z80.tstates;
  unsigned m=bankreg[0]+256*bankreg[1],p=cpu_z80.PC,s=cpu_z80.R1.wr.SP;
  unsigned v=0; memcpy(&v,ramrom+50*16384+56,4);
  unsigned ok=cpu_z80.IFF1 && !cpu_z80.defer_int;
  if(seen && bankreg[0]==54 && p>=0x3200 && p<0x5200){
   if(ok)bad++;
   if(s>=0x2e00 && s<0x2e50 && s<ledit)ledit=s;
   if(s>0x2e50 && s<=0x2eb0 && s<lloop)lloop=s;
  }
  if(seen && ok && m==0x3332){
   samples++;
   if((v&0xffff00ff)!=0x40ff00cd)stub++;
   if(s<lo)lo=s;
   if(s>hi)hi=s;
   if(s>=0x2e00 && s<=0x2eb0)stack++;
  }
  if(ok){
   if(state && t-last>largest){largest=t-last;at=last;}
   if(state==2){
    fprintf(log,"G %llu %lld %llu\n",largest,(long long)at-(long long)begin,t-begin);fflush(log);
    state=0;
   }else if(!state && t-last>editor){editor=t-last;q0=prmap;q1=prpc;q2=m;q3=p;} prpc=p;prmap=m;
   last=t;
  }
  if(m==0x3332 && p==0x25e7){
   if(!seen && access("ea-ready",F_OK)){Z80Execute(&cpu_z80);continue;} if(state)fprintf(log,"OVERLAP %u\n",state);
   unsigned char *tab=ramrom+51*16384+0x31f4;
   if(!access("pad",F_OK)){remove("pad");fprintf(log,"PAD %u %u %u\n",tab[0],tab[1],tab[255]);tab[255]=0x5a;}
   fprintf(log,"TABLE %u %u %u\n",tab[0],tab[1],tab[255]);
   seen=1;begin=t;state=1;largest=elig=0;cmds++;oldvec=v;
   if(cmds==1){lo=65535;ledit=0x2e50;lloop=0x2eb0;}
  }
  if(state==1 && ok)elig++;
  if(m==0x3332 && p==0x4994 && state==1){
   fprintf(log,"D %llu %u %u %u %u %u %04x %04x %04x %04x %08x %08x %llu\n",t-begin,elig,bad,samples,stub,stack,lo,hi,ledit,lloop,oldvec,v,editor);fflush(log);
   fprintf(log,"OUT %04x:%04x %04x:%04x\n",q0,q1,q2,q3);state=2;editor=0;
  }
  Z80Execute(&cpu_z80);
 }
 base+=cpu_z80.tstates;
}
