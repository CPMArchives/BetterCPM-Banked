from pathlib import Path as P
import sys,os
rc=sys.argv[1]=='rc'
def edit(path,old,new):
    f=P(path)
    s=f.read_text()
    assert s.count(old)==1,old
    f.write_text(s.replace(old,new))
# Probe program is a disposable high-memory client, outside MMS.
edit('gen.py'," labels='OWNER",''' from preserve import make
 make(asm,sym,rc,meta,app,port)
 labels='OWNER''')
P('preserve.py').write_bytes(P('../../mmspreserve/client.py').read_bytes())
edit('run.py'," put(b'ACCT    COM',", " put(b'PRES    COM',Path('pres.bin').read_bytes())\n put(b'ACCT    COM',")
edit('run.py',"  print('PASS ABI'", """  run('pres','PRES (OK|FAIL|MASKED)')
  assert b'PRES FAIL' not in t.data
  print('PASS ABI'""")
if os.getenv('QUICK'):
    s=P('run.py').read_text()
    P('run.py').write_text(s[:s.index("  run('mmsmix')")]+s[s.index("  run('pres',"):])
if os.getenv('GUARD')=='1':
    # Serialized public entry only. Keep payload errors on their normal paths.
    d='dispatch.mac'
    edit(d,'BOUNDX:\n        POP BC','BOUNDX:\n        POP BC\n        LD (UNWIND+1),SP')
    edit(d,'        LD (PUB),A\n        LD A,C\n        CP 190','''        LD (PUB),A
        LD A,(BROKEN)
        OR A
        JR NZ,REFUSED
        LD A,C
        CP 190''')
    for buf in ('DBUF','EBUF','MBUF'):
        for old,new in [('JP WREC','JP MWRITE'), ('CALL RREC','CALL MREAD') if buf=='MBUF' else ('JP RREC','JP MREAD')]:
            edit(d,'LD DE,'+buf+'\n        '+old,'LD DE,'+buf+'\n        '+new)
    edit(d,'OKP:    XOR A\n        RET','''OKP:    XOR A
        RET
BROKEN: DB 0
MREAD:  CALL RREC
        JR MFIX
MWRITE: CALL WREC
MFIX:   RET NC
        DI
        LD A,(PUB)
        OR A
        JP Z,STOPX
        LD (BROKEN),A
UNWIND: LD SP,0
        JP INVALID''')
if os.getenv('HIGHSP')=='1':
    edit('preserve.py','LD SP,0B000H','LD SP,0F000H')
