"""Build on private staged sources, leaving the stock builder unchanged."""
import os,sys
from pathlib import Path
import build as study

def stream(tree):
    p=tree/'src/banked/rsx-package.inc'
    s=p.read_text().replace('INBOX   EQU 03200H','')
    s=study.cut(s,'CHUNK:', '; Cold entry',Path(__file__).with_suffix('.inc').read_text())
    p.write_text(s)
    return tree

prepare=study.prepare
study.build.stage=lambda path:stream(prepare(path))
if __name__=='__main__':
    os.environ['CCPDUMP']=str(Path(sys.argv[2]).resolve())
    study.build.build(*(Path(a).resolve() for a in sys.argv[1:]))
