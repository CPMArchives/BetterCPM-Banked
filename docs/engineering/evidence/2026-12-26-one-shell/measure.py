"""cpmsim only. Estimate incremental cost with equal-length input and two trip counts."""
from pathlib import Path
import os,sys,subprocess,re,statistics,shutil
root=Path(os.environ['SHELL_LAB'])
sys.path.insert(0,str(root/'repo/tools'))
from test_romwbw_system import Terminal
from check_banked_usb import PROMPT
subprocess.run(['z80asm','-fb','-oBENCH.COM','bench.mac'],check=True)
for k in (63,62):
    work=Path('cost'+str(k))
    (work/'disks/images').mkdir(parents=True)
    shutil.copyfile('diskdefs',work/'diskdefs')
    shutil.copyfile(root/f'BetterCPM-Banked-1.1-cpmsim/factory/{k}/drivea.dsk',work/'base.dsk')
    from patch import install
    install(work/'base.dsk')
    for f in ('ONE.RSX','BENCH.COM'):
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','base.dsk','../'+f,'0:'+f],cwd=work,check=True)
    def sample(mode,n):
        shutil.copyfile(work/'base.dsk',work/'disks/drivea.dsk')
        sim=root/'bin/cpmsim'
        t=Terminal(sim,work,command=[str(sim)])
        try:
            t.expect(PROMPT)
            for cmd in ('rsx load one',):
                t.type_command(cmd)
                t.expect('RSX updated')
                t.expect(PROMPT)
            t.type_command('bench '+mode+str(n))
            t.expect('SAMPLE OK')
            return int(t.expect(r'CPU executed [0-9]+ t-states').split()[2])
        finally:
            t.close()
    costs={}
    for mode in 'NE':
        samples=[[sample(mode,n) for n in (1,6)] for _ in range(3)]
        costs[mode]=statistics.median((end-start)/200 for start,end in samples)
        print(k,mode,samples,'slope',costs[mode],flush=True)
    for mode in 'E':
        print(k,mode,'incremental t-states',round(costs[mode]-costs['N']),flush=True)
