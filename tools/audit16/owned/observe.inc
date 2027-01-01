static unsigned armed,q_live,mode,entry,tag,user,expected,files,deletes,prefixes,assoc,pds,dma,done,hit;
if(b0 && !done){
 unsigned char *m=BANKZERO;
 if(!armed && (pos==0x1ff8 || pos==0x4c15)){
  FILE *signalfile=fopen("armed","rb");
  if(signalfile){mode=fgetc(signalfile);fclose(signalfile);armed=1;}
 }
 if(armed && pos==0x1ff8)files=count&255;
 /* Synthetic error after the actual producer call, before status test. */
 if(armed && !q_live && pos==AFTER_PC && (mode=='C'||mode=='D')){
  hit=1;ACC=255;tag=m[74];q_live=1;
 }
 if(armed && !q_live && pos==0x19d7 && mode=='I' && !hit){ACC=2;hit=1;}
 if(armed && !q_live && (pos==0x4c15 ||
    ((mode=='T'||mode=='W') && pos==0x4c00+m[0x4c04] && (m[0x1895]&4)))){
  q_live=1;entry=pos==0x4c15?ACC:0;tag=m[74];expected=m[0x48fb];
  if(mode=='S')for(unsigned i=0x1e00;i<0x4000;i++)m[i]=0x76;
  if(mode=='B'||mode=='A'||mode=='F'||mode=='R')m[0x6cef]=7;
  user=m[0x6cef];
 }
 if(q_live){
  if(pos>=0x1e00 && pos<0x4000 && !(mode=='C'||mode=='D'))exit(74);
  if(pos==0xf84)prefixes++;
  if(pos==0x4903)assoc++;
  if(pos==0x5ad7)pds++;
  if(pos==0x4600)dma++;
  if(pos==0x6000 && (count&255)==19){
   deletes++;
   if(m[0x6cef] || m[0x496d]!=1)exit(75);
   for(unsigned i=0;i<11;i++)if(m[0x496e + i]!="$$$     SUB"[i])exit(76);
  }
  if(mode=='R' && pos==REUSER_PC){hit=1;m[pos]=0xc3;m[pos+1]=15;m[pos+2]=0x4c;}
  if(!hit && ((pos==BEFORE_PC && (mode=='B'||mode=='F'))||(pos==AFTER_PC && mode=='A'))){
   hit=1;
   if(mode=='F'){m[pos]=0x3e;m[pos+1]=255;m[pos+2]=0;}
   else {m[pos]=0xc3;m[pos+1]=15;m[pos+2]=0x4c;}
  }
  if(pos==0x4c00+m[0x4c04]+57 || pos==STOP_PC){
   if(mode=='S')for(unsigned i=0x1e00;i<0x4000;i++)if(m[i]!=0x76)exit(77);
   FILE *out=fopen("result","w");
   fprintf(out,"%u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",entry,files,tag,expected,
           m[74],user,m[0x6cef],deletes,prefixes,assoc,pds,dma,pos==STOP_PC,hit);
   fclose(out);done=1;
   if(mode=='S') {m[pos]=0x18;m[pos+1]=0xfe;}
  }
 }
}
