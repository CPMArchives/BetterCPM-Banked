from pathlib import Path
import subprocess,os
from hashlib import sha256
root=Path(os.environ['SHELL_LAB'])
def assemble(n,out):
    subprocess.run(['z80asm','-fb','-o'+out,n+'.mac'],check=True)
for n in ['one','hook','manager','plain']:
    assemble(n,n+'.bin')
def pack(*args):
    subprocess.run(['python3',str(root/'repo/sdk/banked/leaf.py'),'pack',*args,'--fixup','1'],check=True)
pack('ONE','XONE','one.bin','ONE.RSX','--large','--caps','32768')
pack('PLAIN','XTST','plain.bin','PLAIN.RSX')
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
        op(144+(x>>4),0)
        op(144+(x&15),0)
def finish(name,line='X'):
    emit('JP 0','GATE: CALL 0','OR A','RET Z','FAIL: LD DE,MSG','LD C,9','CALL 5','JP 0',
         "MSG: DB 'PROBE FAILED "+name+"',13,10,'$'",
         "FR: DB 1,20,0,0,'XONE',1,0",'DS 10,0',
         "PACKET: DB "+str(128+len(line))+",'"+"'\n        DB '".join(line[i:i+40] for i in range(0,len(line),40) )+"'",'DS 127,0')
    Path(name+'.mac').write_text('\n'.join(code+strings+['        END','']))
    assemble(name,name+'.COM')
def start():
    global code,strings
    code,strings=[],[]
    emit('ASEG','ORG 100H')
for name,ident,depth,line in [
 ('MENU','MENU',1,'A0:FILES'),('FILES','FILES',2,'A0:VIEW'),
 ('VIEW','VIEW',3,'A0:TOOLS'),('TOOLS','TOOLS',4,'A0:BIG;ECHO '),
 ('TOOLS62','TOOLS',4,'A0:MAX62;ECHO '),('LONG','LONG',1,'ECHO ')]:
    if 'ECHO ' in line:
        line+='Ab7x'*((125-len(line))//4)
        line+='Z'*(125-len(line))
    start()
    emit('LD A,(80H)','OR A','JP NZ,RESUME')
    lookup('FR')
    if depth==1:mgmt(3)
    op(128,depth-1)
    op(129,0)
    put(record(ident,depth))
    op(130,depth)
    if depth==4:op(129,255)
    op(0,0)
    for c in line:op(ord(c)+128,ord(c))
    if len(line)==125:op(193,255)
    op(127,128+len(line))
    op(0,128+len(line))
    op(193,255)
    if depth==4:
        emit('LD B,7','LD C,240','LD DE,PACKET','CALL 5','OR A','JP Z,FAIL')
        op(0,253)
        say('COPY REFUSED')
    say(ident+' SAVED '+str(depth)+' LINE '+str(len(line)))
    emit('JP 0','RESUME:')
    lookup('FR')
    op(128,depth)
    for i,x in enumerate(record(ident,depth)):op(1+i,x)
    op(131,depth-1)
    if depth==1:mgmt(4)
    say(ident+' VERIFIED 36 POP '+str(depth-1))
    finish(name,line)
start()
lookup('FR')
op(128,0)
op(129,0)
put(bytes(35))
op(130,255)
put(bytes(1))
op(144,255)
op(130,1)
op(132,1)
op(132,0)
op(128,0)
op(126,0)
op(193,65)
op(0,1)
say('GUARD PASS')
finish('GUARD')
start()
lookup('FR')
op(0,0)
op(128,0)
say('EMPTY PASS')
finish('EMPTY')
start()
lookup('FR')
op(126,0)
op(127,255)
for count in range(118,126):
    chars=[32+((i*37+count*11)%95) for i in range(count)]
    for c in chars:op(c+128,c)
    op(127,128+count)
    for i,c in enumerate(chars):op(i+1,c)
    op(126,0)
say('PACK PASS 118-125')
finish('PACK')
start()
lookup('FR')
mgmt(7)
mgmt(8)
op(0,129)
op(1,66)
say('ORDINARY COPY PASS')
finish('TEST','B')
p=Path('TEST.mac')
p.write_text(p.read_text().replace('XONE','XTST'))
assemble('TEST','TEST.COM')
for p in sorted(Path('.').iterdir()):
    if p.suffix in ('.RSX','.bin','.COM'):print(sha256(p.read_bytes()).hexdigest(),p)
