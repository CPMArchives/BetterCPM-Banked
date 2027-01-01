"""Time the hottest mapped instruction pages inside long masked spans."""
from pathlib import Path
import sys,runpy
p=Path(__file__).resolve().parents[1]/'probe.py'
s=p.read_text().replace('hist[band]+=now-ts;',r'''
   static unsigned page[256],lastpage,lastmap,focus;
   if(!eligible && live && now-prev>=300000 && !focus){
    focus=1;
    fprintf(f,"S %04x %04x %04x %04x\\n",map,pc,st,cpu_z80.R1.wr.BC);
   }
   if(lastmap==0x3332)page[lastpage]+=now-ts;
   lastpage=pc>>8;lastmap=map;
   if(eligible){
    if(live && now-prev>=500000){
      for(int i=0;i<256;i++)if(page[i]>100000)fprintf(f,"P %02x %u\\n",i,page[i]);
    }
    for(int i=0;i<256;i++)page[i]=0;
    focus=0;
   }
   hist[band]+=now-ts;''')
s=s.replace("sp.check_output(['make','-nB','rc2014'],cwd=src,text=True).splitlines()[-1].split()", "(src/'Makefile').read_text().split('\\nrc2014:')[1].splitlines()[1].split()")
exec(compile(s,str(p),'exec'))
