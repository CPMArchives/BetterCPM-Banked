"""Issue individual BDOS operations while the sole remaining line is PING."""
from pathlib import Path
import subprocess,sys
old='control' in sys.argv
cases=['w21','w34','w40','mov','bad','other','otheru']
for name in cases:
    code=['ASEG','ORG 100H']
    def op(c,f='FILE',fail=False):
        code.extend(['LD C,'+str(c),'LD DE,'+f,'CALL 5','INC A' if c in (15,16,19,22,23) else 'OR A',
                     'JP '+('NZ' if (c in (15,16,19,22,23))==fail else 'Z')+',FAIL'])
    if name=='otheru':code+=['LD C,32','LD E,1','CALL 5']
    if name=='bad':
        op(22,fail=True)
    else:
        op(15 if name.startswith('w') else 22)
        code+=['LD C,26','LD DE,DATA','CALL 5']
        op(int(name[1:]) if name.startswith('w') else 21)
        op(16)
        if name=='mov':
            op(19,'DEST')
            op(23,'RENAME')
    if name=='otheru':code+=['LD C,32','LD E,0','CALL 5']
    fname='ALT     SUB' if name in ('other','mov') else '$$$     SUB'
    code+=['LD DE,OK','JR SAY','FAIL: LD DE,NO','SAY: LD C,9','CALL 5','JP 0',
           "OK: DB 'OP PASS "+name.upper()+"',13,10,'$'","NO: DB 'OP FAILED',13,10,'$'",
           f"FILE: DB {int(name!='w21')},'{fname}'",'DS 24,0',
           "RENAME: DB 1,'ALT     SUB'",'DS 4,0',"DEST: DB 1,'$$$     SUB'",'DS 24,0',
           "DATA: DB 4,'PING',13",'DS 122,0','END']
    Path(name+'.mac').write_text(''.join(('' if ':' in x else '        ')+x+'\n' for x in code))
    subprocess.run(['z80asm','-fb','-o'+name+'.com',name+'.mac'],check=True)
s=Path('testqueue.py').read_text()
s=s.replace('for key,lines in [',f"""cases={cases!r}
for key in cases:cpm(str(P/(key+'.com')),'0:'+key+'.com')
for key,lines in [(key,[key.upper(),'PING']) for key in cases]+[""")
a=s.index("    test('submit same'")
b=s.index("    test('ver /v',ver)",a)
s=s[:a]+"""    for key in cases:
        credit='D2' if CONTROL or key in ('bad','other','otheru') else 'E1'
        test('submit '+key,'OP PASS '+key.upper(),credit+'RESOLVER>PING',count=1)
    test('rsx unload shll','RSX updated')
    assert b'OP FAILED' not in t.data
""".replace('CONTROL',str(old))+s[b:]
s=s.replace("len(packets)==5","len(packets)==2").replace("else '.txt'","else '.ops'")
Path('runops.py').write_text(s)
