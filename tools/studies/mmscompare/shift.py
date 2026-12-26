from pathlib import Path
def generate():
 s=Path('test.mac').read_text()
 result=s[:s.index('        LD A,(082H)')]+'        ; @enter@\n'
 def call(name,handle,owner=1,fail=False):
  nonlocal result
  loc={'alloc':3,'drop':6,'read':9,'write':12}[name]
  result+=f'''        LD HL,{handle}
        LD A,{owner}
        LD BC,{int(name=='alloc')}
        LD DE,0A101H
        CALL {0x5600+loc}
        JP {'NC' if fail else 'C'},BAD
'''
  if name=='alloc':
   result+=f'        LD DE,{handle}\n        OR A\n        SBC HL,DE\n        JP NZ,BAD\n'
 def check():
  nonlocal result
  result+='        XOR A\n        LD (0A101H),A\n'
  call('read',1)
  result+='        LD A,(0A101H)\n        CP 077H\n        JP NZ,BAD\n'
 for i in range(3):call('alloc',i)
 result+='        LD A,077H\n        LD (0A101H),A\n'
 call('write',1)
 call('drop',0)
 check()
 call('alloc',0,2)
 check()
 call('read',1,2,True)
 call('drop',1)
 call('read',1,1,True)
 call('alloc',1,2)
 call('read',1,1,True)
 call('read',1,2)
 return result+'        LD DE,OK\n        JR EXIT\n'+s[s.index('BAD:    LD DE,FAIL'):]
