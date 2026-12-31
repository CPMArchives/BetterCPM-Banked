"""Private cpmsim observers using the runtime source in a Banked kit."""
import json,os,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
TOOLS=HERE.parent

def observe(src,media,control):
    with TemporaryDirectory(dir='/tmp') as temp:
        w=Path(temp)
        builder=TOOLS/'build_cpmsim_stack_trace.py'
        # The runtime ships the simulator without the utility suite.
        build=w/'build.py'
        build.write_text(builder.read_text().replace(",'cpmsim/srctools'",''))
        config=w/'bands'
        config.write_text('loop 2e50 2eb0 0\neditor 2e00 2e50 0\n')
        env=dict(os.environ,PYTHONPATH=str(TOOLS),BCPM_STACK_CONFIG=str(config))
        def run(*args):
            return subprocess.check_output([sys.executable,'-B',*args],env=env,text=True)
        data={}
        for name,header in [('stack',TOOLS/'cpmsim_stack_trace.h'),('gates',HERE/'gates.h'),('cycles',HERE/'cycles.h')]:
            (w/'cpmsim_stack_trace.h').write_bytes(header.read_bytes())
            lab=w/name
            compiled=json.loads(run(build,src,'--output',lab))
            (lab/'Banked-linear').symlink_to(lab/'cpmsim',target_is_directory=True)
            sim=lab/'cpmsim/cpmsim'
            if name=='cycles':
                data[name]=json.loads(run(HERE/'cycles.py',sim,control,media/'base/cpmsim-63/drivers.img'))
                continue
            rows={}
            for case in ('full','swap','interrupted','stacks','integration','regress'):
                trace=w/(name+case)
                env['BCPM_STACK_TRACE' if name=='stack' else 'CCP_GATES']=str(trace)
                if case=='regress':
                    result=run(HERE/'regress.py',media/'base/cpmsim-63/drivers.img',sim)
                else:
                    flag='CCP_'+case.upper()
                    env[flag]='1'
                    result=run(HERE/'direct.py',media,lab,'base','cpmsim','63')
                    env.pop(flag)
                assert 'PASS' in result.splitlines()[-1]
                lines=trace.read_text().splitlines()
                if name=='stack':
                    rows[case]={band:max(int(s.split()[2]) for s in lines if s.startswith('MIN '+band+' '))
                                for band in ('loop','editor')}
                else:
                    rows[case]=list(map(int,lines[-1].split()))
            data[name]=rows
        return data

if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions required')
    print(json.dumps(observe(*(Path(a).resolve() for a in sys.argv[1:])),indent=2))
