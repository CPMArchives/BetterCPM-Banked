"""Ordinary candidate-package qualification. Argument: qualification workspace."""
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ProcessPoolExecutor,as_completed
import os,sys,json,shutil,contextlib,traceback
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
import target
from check_banked_install import exercise
out=root/('native-parallel'+target.suffix)
def run(case):
 suffix,kind,host,upgrade=case
 key=f'{kind}{suffix}-{host}-'+('upgrade' if upgrade else 'fresh')
 kit=target.kit(root,'Slices'+suffix)
 prior=root/f'previous-{target.previous}'/f'BetterCPM-Banked-{target.previous}-Slices{suffix}'
 result=dict(case=key)
 with (out/(key+'.log')).open('w') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
  with TemporaryDirectory(dir=out) as td:
   w=Path(td)
   try:
    exercise(w,root/'package-lab',kit,kind,host,upgrade,prior if upgrade else None)
    result['status']='PASS'
   except Exception:
    traceback.print_exc();result['status']='FAIL'
   finally:
    if (w/'transcript.txt').exists():shutil.copyfile(w/'transcript.txt',out/(key+'.terminal'))
 (out/(key+'.json')).write_text(json.dumps(result)+'\n')
 return result
if __name__=='__main__':
 out.mkdir(exist_ok=False)
 cases=[(suffix,kind,host,up) for suffix in ('','-MMS') for kind in ('hd512','hd1k') for host in ('stock','62','63') for up in (False,True)]
 results=[]
 with ProcessPoolExecutor(max_workers=int(os.environ.get('INSTALL_JOBS', '4'))) as pool:
  for f in as_completed([pool.submit(run,c) for c in cases]):
   result=f.result();results.append(result);print(json.dumps(result),flush=True)
 assert len(results)==24 and len({r['case'] for r in results})==24
 assert all(r['status']=='PASS' for r in results),results
 print('ALL NATIVE CASES PASSED',flush=True)
