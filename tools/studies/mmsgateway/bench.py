"""Use the same resident suite then isolate a 4096-byte aligned operation."""
from pathlib import Path
p=Path('checkclient.mac')
s=p.read_text()
def measure(op,start,end):
 return f'''        LD A,{start}
        OUT (115),A
        CALL {op}
        LD A,{end}
        OUT (115),A
        JP C,BAD'''
s=s.replace('        CALL READ\n        JP C,BAD',measure('READ',211,212))
s=s.replace('        CALL FREEALL',measure('WRITE',213,214)+'\n        CALL FREEALL')
p.write_text(s)
p=Path('run.py')
s=p.read_text()
s=s[:s.index("  run('admtst'")]+"""  run('admtst','MMS PASS')
  run('q5check','MMS PASS')
"""+s[s.index("  print('PASS',tag"):]
p.write_text(s)
