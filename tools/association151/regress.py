"""Replay release regression fixtures against the maintenance layout.

Arguments: COMPOSED PROFILES RUNTIME AUX_RUNTIME OUTPUT. The separate AUX
runtime supplies private FIFO paths for the existing driver fixture.
"""
import os, sys, subprocess
from pathlib import Path
if not __debug__:raise SystemExit('Enable Python assertions')
media,profiles,runtime,aux,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
out.mkdir(parents=True,exist_ok=False)
(out/'composed').symlink_to(media);(out/'profiles').symlink_to(profiles)
environment={k:v for k,v in os.environ.items() if not k.startswith('CCP_')}
environment.update(PYTHONPATH='tools',CCP_CYCLES=str(out/'cycles'))
for mode,machine,k in [('base',m,k) for m in ('cpmsim','romwbw') for k in (62,63)]+[(p,m,63) for p in ('plain','tc') for m in ('cpmsim','romwbw')]:
 key=f'{mode}-{machine}-{k}'
 cases=[('main',{})]
 if mode=='base' and k==63:
  cases += [(name,{'CCP_'+name.upper():'1'}) for name in ('startup','session','swap','interrupted','rollback','stacks','boundary','integration')]
  cases += [('fallback',{'CCP_FAULT':'crc'}),('limits',{'CCP_FAULT':'missing','CCP_LIMITS':'1'})]
 if mode=='tc':cases += [('integration',{'CCP_INTEGRATION':'1'})]
 for name,flags in cases:
  print(key,name,flush=True)
  with (out/(key+'-'+name+'.log')).open('wb') as log:
   subprocess.run([sys.executable,'-Bu','tools/ccp15/direct.py',media,runtime,mode,machine,str(k)],env=dict(environment,**flags),stdout=log,stderr=subprocess.STDOUT,check=True)
 print(key,'drivers',flush=True)
 with (out/(key+'-drivers.log')).open('wb') as log:
  subprocess.run([sys.executable,'-Bu','tools/ccp15/test_combined.py',out,mode,machine,str(k)],env=dict(environment,DRIVER_LAB=str(aux if machine=='cpmsim' else runtime)),stdout=log,stderr=subprocess.STDOUT,check=True)
print('REGRESSION COMPLETE',flush=True)
