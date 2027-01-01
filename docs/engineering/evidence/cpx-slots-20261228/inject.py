from pathlib import Path
assert Path('standard/build-state.json').exists() and not Path('.git').exists()
for tree,rev,where in [('.', '6aebccdb','04FDAH'),('standard','v1.4.1','CPTABLE+32')]:
 p=Path(tree)/'src/bios/config.mac'
 s=p.read_text()
 assert 'SHIFT:  INC HL' not in s
 i=s.index('        LD      A,(HL)',s.index('BF_CPXCTL:'))
 j=s.index('BCX_DONE:',i)
 p.write_text(s[:i]+Path('profile.inc').read_text().replace('VALUES',where)+s[j:])
