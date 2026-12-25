from check_banked_calls import assemble
def make(w,mode):
 def asm(name,base,body):
  s=f'        ASEG\n        ORG {base}\n'+body+'        END\n'
  return assemble(w,'z80asm',name,s,base)[0]
 def mark(n):return f'        LD A,{n}\n        OUT (115),A\n'
 def transfer(unit,peer,n,op,target='MOVE'):
  return f'''        LD HL,{unit}
        LD DE,{peer}
        LD B,{n%256}
        LD C,{op}
        CALL {target}
'''
 def task(k,op):
  return ''.join(transfer((3*k+i)*256,addr,n,op) for i,(addr,n) in enumerate([(256,256),(0x8100,30),(0x9000,218)]))
 body='        LD SP,08000H\n'+mark(220)+mark(221)+transfer(1536,1792,256,2)+mark(222)
 for k in (0,1):
  body+=mark(223+2*k)+task(k,1)+task(1-k,0)+mark(224+2*k)
 body+=mark(227)
 for args in [(1,1792,256,2),(0,0x8100,31,0),(0,0xfc80,2,0),(0,0,1,2),(0,0,1,1),(0,256,1,3)]:
  body+=transfer(*args,target='INVALID')
 body+=mark(228)+mark(229)+'''        JP 09003H
INVALID: CALL SETUP
        LD A,B
        OUT (37),A
        LD A,C
        OUT (36),A
        IN A,(36)
        OR A
        RET NZ
FAIL:   HALT
        JR FAIL
SETUP:  LD A,L
        OUT (32),A
        LD A,H
        OUT (33),A
        LD A,E
        OUT (34),A
        LD A,D
        OUT (35),A
        RET
MOVE:   CALL SETUP
'''
 if mode=='bulk':body+='        LD A,B\n        OUT (37),A\n'
 body+='''        LD A,C
        OUT (36),A
        IN A,(36)
        OR A
        JR NZ,FAIL
'''
 if mode=='record':body+='''        INC HL
        LD A,C
        CP 2
        JR NZ,ADDRESS
        INC DE
        JR MORE
ADDRESS: LD A,E
        ADD A,128
        LD E,A
        JR NC,MORE
        INC D
MORE:   DJNZ MOVE
'''
 body+='        RET\n'
 driver=asm('driver',256,body)
 # 9000h enters the loader. 9003h restores bank 1 and resumes its COM.
 loader=asm('loader',0x9000,f'''        JP ENTER
        LD A,1
        OUT (21),A
        JP 0110H
ENTER:  LD A,4
        OUT (21),A
        LD HL,DATA1
        LD DE,0100H
        LD BC,{len(driver)}
        LDIR
        JP 0100H
DATA1:  DB 0
''')[:-1]+driver
 client=asm('switch',256,f'''        DI
        LD HL,IMAGE
        LD DE,09000H
        LD BC,{len(loader)}
        LDIR
        JP 09000H
        NOP
        LD SP,0B000H
        LD DE,OK
        LD C,9
        CALL 5
        JP 0
OK:     DB 'SWITCH PASS$'
IMAGE:  DB 0
''')
 print('driver',len(driver),flush=True)
 return client[:-1]+loader
