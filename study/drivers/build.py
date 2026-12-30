import sys, os, json
from pathlib import Path
W=Path(__file__).resolve().parent
ROOT=W.parents[1]
kind=sys.argv[1]; k=int(sys.argv[2])
out=(W if len(sys.argv)==3 else W/'plain')/f'{kind}-{k}-build'
out.mkdir(parents=True,exist_ok=True)
if k==63:
    sys.path.insert(0,str(ROOT/'tools'))
    from build_banked_tpa import stage
    tools=stage(out,'linear' if kind=='cpmsim' else 'rc2014',mms=len(sys.argv)==3)
    # import under staged source after starting a new interpreter
    os.execve(sys.executable,[sys.executable,'-B',str(W/'link.py'),kind,str(k),str(tools),str(out)],os.environ)
else:
    os.execve(sys.executable,[sys.executable,'-B',str(W/'link.py'),kind,str(k),str(ROOT/'tools'),str(out)],os.environ)
