from pathlib import Path
import subprocess,os
from hashlib import sha256
root=Path(os.environ['SHELL_LAB'])
def assemble(n,out):
    subprocess.run(['z80asm','-fb','-o'+out,n+'.mac'],check=True)
for n,service,opts in [('line','XLIN',[]),('frame','XFRM',['--large'])]:
    assemble(n,n+'.bin')
    subprocess.run(['python3',str(root/'repo/sdk/banked/leaf.py'),'pack',n.upper(),service,n+'.bin',n.upper()+'.RSX','--fixup','1',*opts],check=True)
assemble('hook','hook.bin')
def emit(*args):
    code.extend(s if ':' in s.split()[0] else '        '+s for s in args)
def lookup(which):
    emit('LD DE,'+which,'LD C,182','CALL 5','OR A','JP NZ,FAIL','LD (GATE+1),HL')
def mgmt(op):
    emit('LD B,'+str(op),'LD C,240','LD DE,PACKET','CALL 5','OR A','JP NZ,FAIL')
def op(e,want):
    emit('LD E,'+str(e),'CALL GATE','LD A,L','CP '+str(want),'JP NZ,FAIL')
def say(text):
    label='M'+str(len(strings))
    strings.append(label+": DB '"+text+"',13,10,'$'")
    emit('LD DE,'+label,'LD C,9','CALL 5')
def record(name,depth):
    return name.ljust(8).encode()+bytes(((i*79+depth*67)&255) for i in range(28))
def put(data):
    for x in data:
        op(128+(x>>4),0)
        op(128+(x&15),0)
def finish(name,line='X'):
    emit('JP 0','GATE: CALL 0','OR A','RET Z','FAIL: LD DE,MSG','LD C,9','CALL 5','JP 0',
         "MSG: DB 'PROBE FAILED "+name+"',13,10,'$'",
         "FR: DB 1,20,0,0,'XFRM',1,0",'DS 10,0',
         "LN: DB 1,20,0,0,'XLIN',1,0",'DS 10,0',
         "PACKET: DB "+str(128+len(line))+",'"+"'\n        DB '".join(line[i:i+40] for i in range(0,len(line),40) )+"'",'DS 127,0')
    Path(name+'.mac').write_text('\n'.join(code+strings+['        END','']))
    assemble(name,name+'.COM')
def start():
    global code,strings
    code,strings=[],[]
    emit('ASEG','ORG 100H')
for name,ident,depth,line,bulk in [
 ('MENU','MENU',1,'A0:FILES',False),('FILES','FILES',2,'A0:VIEW',True),
 ('VIEW','VIEW',3,'A0:BIG;ECHO ',False),('VIEW62','VIEW',3,'A0:MAX62;ECHO ',False),
 ('BULK','BULK',1,'ECHO ',True),('BYTE','BYTE',1,'ECHO ',False)]:
    if 'ECHO ' in line:
        line+='Ab7x'*((125-len(line))//4)
        line+='Z'*(125-len(line))
    start()
    emit('LD A,(80H)','OR A','JP NZ,RESUME')
    if depth==1:
        for owner in ('LN','FR'):
            lookup(owner)
            mgmt(3)
    lookup('FR')
    op(4,depth-1)
    op(1,0)
    put(record(ident,depth))
    op(2,depth)
    if depth==3:op(1,255)
    lookup('LN')
    op(0,0)
    if bulk:
        mgmt(7)
        mgmt(8)
    else:
        for c in line:op(ord(c)+128,ord(c))
        if len(line)==125:op(128+65,255)
        op(127,128+len(line))
    op(0,128+len(line))
    op(128+65,255)
    say(ident+' SAVED '+str(depth)+' LINE '+str(len(line))+(' COPY' if bulk else ' BYTE'))
    emit('JP 0','RESUME:')
    lookup('FR')
    op(4,depth)
    for i,x in enumerate(record(ident,depth)):op(64+i,x)
    op(3,depth-1)
    if depth==1:
        mgmt(4)
        lookup('LN')
        mgmt(4)
    say(ident+' VERIFIED 36 POP '+str(depth-1))
    finish(name,line)
start()
lookup('FR')
op(4,0)
op(1,0)
put(bytes(35))
op(2,255)
put(bytes(1))
op(128,255)
op(2,1)
op(5,1)
op(5,0)
op(4,0)
lookup('LN')
op(126,0)
op(128+65,65)
op(0,1)
say('GUARD PASS incomplete frame excess nibble failed return partial line')
finish('GUARD')
start()
lookup('LN')
op(0,0)
lookup('FR')
op(4,0)
say('BOTH EMPTY')
finish('EMPTY')
for p in sorted(Path('.').iterdir()):
    if p.suffix in ('.RSX','.bin','.COM'):print(sha256(p.read_bytes()).hexdigest(),p)
# Isolate manager selection, held-reference and busy-line semantics.
start()
lookup('LN')
mgmt(3)
op(126,0)
op(193,65)
op(127,129)
op(194,255)
op(1,65)
mgmt(7)
op(1,65)
mgmt(8)
op(0,129)
op(1,66)
op(126,0)
mgmt(4)
say('OBSERVED COPY REPLACED BUSY LINE')
finish('BUSY','B')
