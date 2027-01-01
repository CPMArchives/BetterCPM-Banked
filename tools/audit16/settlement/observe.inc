/* Disposable emulator only. Replace the retired loader span at refusal.
   No executable image on disk is patched. */
static unsigned trial_live, trial_mode, trial_end, trial_deletes, trial_prefix;
static unsigned trial_assoc, trial_pds, trial_dma, trial_active, trial_user;
static unsigned trial_result=256, trial_boot, trial_entry;
static unsigned trial_kind, trial_file, trial_injected;
if(!trial_kind){
 FILE *settings=fopen("kind","rb");
 if(!settings)exit(70);
 trial_kind=fgetc(settings);
 fclose(settings);
}
static unsigned trial_armed;
if(b0 && !trial_armed && (pos==0x1ffb || pos==0x19d7 || pos==0x4c15)){
 FILE *signalfile=fopen("armed","rb");
 if(signalfile){fclose(signalfile);trial_armed=1;}
}
if(b0 && trial_armed && !trial_live){
 unsigned char *m=BANKZERO;
 if(pos==0x1ffb)trial_file=count&255;
 /* Model publishing an exhausted-stream tag only on successful CS_FILE. */
 if(pos==0x200e && trial_kind=='L' && trial_file==19 && m[0x4a]==1)m[0x4a]=2;
 if(pos==0x19d7 && trial_kind=='R' && !trial_injected){
  ACC=2; trial_injected=1;
 }
}
if (b0 && trial_armed && pos==0x4c15 && !trial_live) {
 unsigned char *m=BANKZERO;
 FILE *input=fopen("fixture","rb");
 if(!input)exit(71);
 trial_mode=fgetc(input);
 trial_end=(m[4+0x4c00]+0x4c00)+57;
 trial_entry=ACC;
 if(trial_kind=='U')m[0x6cef]=7;
 trial_user=m[0x6cef];
 trial_active=m[0x4a];
 if(trial_mode) {
  unsigned r=m[0x4c16]+256*m[0x4c17], a=trial_end-57;
  if(m[r+5]!=0x11 || m[r+10]!=0x11 || m[a+34]!=0xcd ||
     m[a+35]!=6 || m[a+36]!=0x1e || m[0x4bf3])exit(72);
  m[r+6]=fgetc(input); m[r+7]=fgetc(input);
  m[r+11]=fgetc(input); m[r+12]=fgetc(input);
  m[a+35]=0x9f; m[a+36]=0x19;
  if(fread(m+0x199f,1,0xb7,input)!=0xb7)exit(73);
  for(unsigned i=0x1e00;i<0x4000;i++)m[i]=0x76;
 }
 fclose(input);
 trial_live=1;
}
if(trial_live && b0){
 unsigned char *m=BANKZERO;
 if(pos>=0x1e00 && pos<0x4000){
  if(trial_mode)exit(74);
  if(pos==0x1e06)trial_boot++;
 }
 if(pos==0xf84)trial_prefix++;
 if(pos==0x4903)trial_assoc++;
 if(pos==0x5ad7)trial_pds++;
 if(pos==0x4600)trial_dma++;
 if(pos==0x6000 && (count&255)==19){
  trial_deletes++;
  if(m[0x6cef] || m[0x496d]!=1)exit(75);
  for(unsigned i=0;i<11;i++)if(m[0x496e + i]!="$$$     SUB"[i])exit(76);
 }
 if(pos==0x19de && trial_mode)trial_result=ACC;
 if(pos==trial_end || (trial_mode && pos==0x19f1)){
  unsigned changes=0;
  if(trial_mode)for(unsigned i=0x1e00;i<0x4000;i++)changes+=(m[i]!=0x76);
  FILE *out=fopen("result","w");
  fprintf(out,"%u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",
    trial_entry,trial_active,m[0x4a],trial_user,m[0x6cef],trial_deletes,trial_result,
    trial_boot,trial_prefix,trial_assoc,trial_pds,trial_dma,pos==trial_end,changes,m[0x1895]&4,trial_file,trial_injected);
  fclose(out);
  trial_live=0;
  /* Park the disposable guest before shell transfer. Let the UART drain. */
  m[pos]=0x18; m[pos+1]=0xfe;
 }
}
