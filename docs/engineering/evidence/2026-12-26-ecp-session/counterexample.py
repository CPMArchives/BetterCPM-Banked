"""Expect the observed excess PING only in the unbound control."""
from pathlib import Path
p=Path('run.py')
s=p.read_text()
a="'90RESOLVER>runmax',big,'F REPORT ','ECP budget',*zero,count=4"
assert s.count(a)==1
p.write_text(s.replace(a,"'82RESOLVER>runmax',big,'F REPORT ','81RESOLVER>ping',*pops,count=5"))
