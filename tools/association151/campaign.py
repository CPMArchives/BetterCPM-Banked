"""Run the complete input campaign against a composed maintenance build.

COMPOSED CP RC ROM CP_OBSERVER RC_OBSERVER OUTPUT. Run from repository root
with PYTHONPATH=tools. OUTPUT must be fresh. Never modifies source media.
"""
import os,sys,subprocess
# Avoid importing the adjacent guest fixture queue.py as the standard library queue.
from pathlib import Path
if sys.path[0]==str(Path(__file__).resolve().parent):
 sys.path.pop(0)
from concurrent.futures import ThreadPoolExecutor
if not __debug__:raise SystemExit('Enable Python assertions')
composed,cp,rc,rom,cpobs,rcobs,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
out.mkdir(parents=True,exist_ok=False)
matrix=out/'matrix'
for key,mode,k in [('factory-mms','base',63),('factory-63','plain',63),('factory-62','base',62),('62-basic','base',62),('63-tcap','tc',63)]:
 for machine in ('cpmsim','romwbw'):
  dest=matrix/key/machine;dest.mkdir(parents=True)
  (dest/'drivers.img').symlink_to(composed/mode/f'{machine}-{k}'/'drivers.img')
def execute(name,command,env):
 print(name,flush=True)
 with (out/(name+'.jsonl')).open('wb') as log,(out/(name+'.err')).open('wb') as err:
  subprocess.run(command,env=env,stdout=log,stderr=err,check=True)

pool=ThreadPoolExecutor(max_workers=int(os.getenv('INPUT_JOBS','1')))
tasks=[]
for machine,sim,obs in [('cpmsim',cp,cpobs),('romwbw',rc,rcobs)]:
 profiles=['factory-mms','factory-63','factory-62' if machine=='cpmsim' else '62-basic','63-tcap']
 env={k:v for k,v in os.environ.items() if k not in ('WARM','REPEAT','EDIT','CROSS','CANCEL','ANSI')}
 env['PYTHONPATH']='tools'
 if machine=='romwbw':env['ROM']=str(rom)
 else:env.pop('ROM',None)
 jobs=[('native-cpmsim' if machine=='cpmsim' else 'matrix-romwbw',sim,{},[f'{p}:{m}:8' for p in profiles for m in ('c','direct')]),
       ('overlay-'+machine,obs,{},['factory-mms:c:0','factory-mms:c:2']+(['factory-mms:c:8'] if machine=='cpmsim' else [])+(['factory-mms:c:255'] if machine=='cpmsim' else [f'{p}:c:255' for p in profiles])+['factory-mms:b:8','factory-mms:s:8','factory-mms:direct:255']),
       ('ansi-'+machine,obs,{'ANSI':'1'},['63-tcap:c:255']),
       ('neighbors-'+machine,obs,{},[f'{p}:c:255' for p in profiles]),
       ('warm-'+machine,obs,{'WARM':'1'},(['factory-mms:c:0'] if machine=='cpmsim' else [])+[f'{p}:c:255' for p in profiles]),
       ('repeated-'+machine,sim,{'REPEAT':'3','EDIT':'1'},[f'{p}:c:8' for p in profiles]),
       ('cancel-'+machine,obs,{'CANCEL':'1'},[f'{p}:c:8' for p in profiles]),
       ('cross-'+machine,sim,{'CROSS':'1'},['factory-mms:c:255','factory-mms:b:255',f'{profiles[2]}:c:255'])]
 for name,exe,flags,args in jobs:
  tasks.append(pool.submit(execute,name,[sys.executable,'-Bu','tools/association151/run.py',exe,matrix,out,*args],dict(env,**flags)))
 name='queues-'+('cp' if machine=='cpmsim' else 'rc')
 tasks.append(pool.submit(execute,name,[sys.executable,'-Bu','tools/association151/queue.py',sim,composed/'base'/f'{machine}-63/drivers.img',out/name],env))
pool.shutdown(wait=True)
for task in tasks:task.result()
subprocess.run([sys.executable,'-B','tools/association151/check.py',out],check=True)
