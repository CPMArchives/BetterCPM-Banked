"""Alternating paired cpmsim measurements. Includes PTY echo and scheduling."""
import json, shutil, sys, time
from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import median
from hashlib import sha256
from test_romwbw_system import Terminal

def sample(sim, image):
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        (work/'disks/images').mkdir(parents=True)
        shutil.copyfile(image,work/'disks/drivea.dsk')
        terminal=Terminal(sim,work,command=[str(sim)])
        prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
        try:
            terminal.expect(prompt,30)
            def batch():
                start=time.perf_counter_ns()
                for _ in range(20):
                    terminal.type_command('echo latency')
                    terminal.expect(r'\nlatency\r',10)
                    terminal.expect(prompt,10)
                return (time.perf_counter_ns()-start)/20000
            batch()
            return median(batch() for _ in range(5))
        finally:
            terminal.close()

if __name__=='__main__':
    sim,base,trial=map(lambda arg:Path(arg).resolve(),sys.argv[1:])
    data={base:[],trial:[]}
    for i in range(8):
        for image in ((base,trial) if i%2==0 else (trial,base)):
            data[image].append(round(sample(sim,image),2))
    print(json.dumps([dict(sha256=sha256(i.read_bytes()).hexdigest(),
        us_per_command=data[i],median_us=median(data[i])) for i in data],indent=2))
