"""Measure matched commands after line editing and before the next prompt."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,shutil,sys
from test_romwbw_system import Terminal

def sample(sim,image):
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        (work/'disks/images').mkdir(parents=True)
        shutil.copyfile(image,work/'disks/drivea.dsk')
        counter=work/'counts'
        os.environ['CCP_CYCLES']=str(counter)
        t=Terminal(sim,work,command=[str(sim)])
        prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
        try:
            t.expect(prompt,30)
            results={}
            for command in ('rem test','echo latency','var a=One','echo %A%'):
                rows=[]
                for _ in range(4):
                    n=len(counter.read_text().splitlines()) if counter.exists() else 0
                    t.type_command(command)
                    t.expect(prompt,30)
                    lines=counter.read_text().splitlines()
                    assert len(lines)==n+1,(command,lines)
                    rows.append(list(map(int,lines[-1].split())))
                results[command]=rows
            return results
        finally:
            t.close()

if __name__=='__main__':
    sim,base,trial=map(lambda a:Path(a).resolve(),sys.argv[1:])
    print(json.dumps(dict(columns=['t_states','bank_changes','enabled_bank2_instructions','largest_irq_gap_in_window'],
        baseline=sample(sim,base),trial=sample(sim,trial)),indent=2))
