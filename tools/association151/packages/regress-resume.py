"""Resume private regression fixtures: WORKSPACE RUNTIME AUX_RUNTIME.

Stop the serial runner first. Retain only completed matching-image logs.
"""
from pathlib import Path
import os,sys,subprocess,json,re,hashlib
from concurrent.futures import ThreadPoolExecutor,as_completed
r=Path(sys.argv[1]).resolve();repo=Path(__file__).resolve().parents[3]
media=r/'fixed/composed';profiles=r/'fixed/profiles';runtime=Path(sys.argv[2]).resolve();aux=Path(sys.argv[3]).resolve();out=r/'regression-fixed'
env={k:v for k,v in os.environ.items() if not k.startswith('CCP_')};env['PYTHONPATH']=str(repo/'tools')
cases=[]
for mode,machine,k in [('base',m,k) for m in ('cpmsim','romwbw') for k in (62,63)]+[(p,m,63) for p in ('plain','tc') for m in ('cpmsim','romwbw')]:
 flags=[('main',{}),('drivers',{})]
 if mode=='base' and k==63:
  flags += [(n,{'CCP_'+n.upper():'1'}) for n in ('startup','session','swap','interrupted','rollback','stacks','boundary','integration')]
  flags += [('fallback',{'CCP_FAULT':'crc'}),('limits',{'CCP_FAULT':'missing','CCP_LIMITS':'1'})]
 if mode=='tc':flags += [('integration',{'CCP_INTEGRATION':'1'})]
 for name,f in flags:cases.append((mode,machine,k,name,f))
def run(case):
 mode,machine,k,name,flags=case;key=f'{mode}-{machine}-{k}-{name}';log=out/(key+'.log')
 if log.exists():
  text=log.read_text();last=text.splitlines()[-1] if text.splitlines() else ''
  binding=re.search(r'^(?:source|image) ([0-9a-f]{64})(?: |$)',text,re.M)
  expected=hashlib.sha256((media/mode/f'{machine}-{k}/drivers.img').read_bytes()).hexdigest()
  if binding and binding.group(1)==expected and 'Traceback' not in text and (last=='DRIVERS VERIFIED' if name=='drivers' else 'PASS' in last):return dict(case=key,status='PASS',result='retained completed serial invocation')
 command=[sys.executable,'-Bu',str(repo/'tools/ccp15/direct.py'),str(media),str(runtime),mode,machine,str(k)]
 if name=='drivers':command=[sys.executable,'-Bu',str(repo/'tools/ccp15/test_combined.py'),str(out),mode,machine,str(k)]
 e=dict(env,**flags)
 if name=='drivers':e['DRIVER_LAB']=str(aux if machine=='cpmsim' else runtime)
 with log.open('wb') as f:subprocess.run(command,cwd=repo,env=e,stdout=f,stderr=subprocess.STDOUT,check=True)
 return dict(case=key,status='PASS',result='completed isolated concurrent invocation')
with ThreadPoolExecutor(max_workers=4) as pool:
 results=[f.result() for f in as_completed([pool.submit(run,c) for c in cases])]
assert len(results)==38 and len({r['case'] for r in results})==38
(out/'invocations.json').write_text(json.dumps(sorted(results,key=lambda r:r['case']),indent=2)+'\n')
with (r/'regression-fixed.log').open('a') as f:f.write('\nREGRESSION COMPLETE\n')
print('ALL 38 RETAINED REGRESSIONS PASSED',flush=True)
