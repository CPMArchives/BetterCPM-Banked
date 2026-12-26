"""Use the exhaustion client immediately after installation on a clean pool."""
from pathlib import Path
p=Path('gen.py')
s=p.read_text().replace("Path('suite.mac').read_text()+Path('hold.mac').read_text()", "Path('../exhaust.mac').read_text()")
p.write_text(s)
p=Path('run.py')
s=p.read_text()
p.write_text(s[:s.index('  for n in range(2):')]+"""  run('big','PASS 64512')
"""+s[s.index("  print('PASS',tag"):])
p=Path('gen.py')
p.write_text(p.read_text().replace("Path('../exhaust.mac')","Path('strict.mac')"))
Path('strict.mac').write_text(Path('../exhaust.mac').read_text().replace("        LD A,(0AA20H)\n        CP (HL)", """        LD A,(0AA20H)
        PUSH AF
        SUB (HL)
        CP 1
        JP NZ,BAD
        POP AF
        CP (HL)"""))
