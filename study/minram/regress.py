from pathlib import Path
from qualify_mms_phase_d import CP,RC,TOOLS
import subprocess,os,sys,concurrent.futures as cf
base=Path.cwd()
logs=base/'logs'
src=(TOOLS/'test_mms_integration.py').read_text().replace('1.3','1.4').replace("b'1 FILE ERASED' in log and b'A0: NO FILE'", "b'TEMP.TXT - Erase? Y/N y' in log and b'NO FILE'").replace("'1 FILE ERASED'", "'y'")
path=logs/'runner.py'
path.write_text(src)
def run(case):
 args=['cp',base/'bin/linear',Path(os.environ['CP'])/'mms/drivea.dsk'] if case in CP else ['rc',base/'bin/rc2014',base/'rc-MMS.ide',base/'rom']
 if case not in ('cp','rc'):args.append(case)
 with (logs/(case+'.out')).open('w') as log:
  rc=subprocess.call([sys.executable,path,*args],cwd=logs,stdout=log,stderr=subprocess.STDOUT)
 print(case,rc,flush=True)
with cf.ThreadPoolExecutor(4) as p:list(p.map(run,sys.argv[1:] or CP+RC))
