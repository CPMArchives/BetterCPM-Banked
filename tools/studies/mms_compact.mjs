// Run with node tools/studies/mms_compact.mjs. This purpose-built model
// interprets the source below. It does not emit opcodes or run an OS.
// It models only the flags, ports and Z80 operations needed by this probe.
// Stack is abstract, gateway execution redirects to the source instructions,
// and transfer loops are accelerated. No timing or interrupt simulation.
// Use the mms8m harness for future real assembly and guest qualification.
// CAP=7 is a high-byte threshold, exactly 256 seven-byte records.
// RC code uses a separate seven-byte scratch at 57F9h within the slot.
const source = `; Kernel only, DI. A owner 1..127. BC units / ordinal. HL handle.
; DE transfer buffer. Carry on error. BC=0 requests 65536 units. COUNT returns Carry:HL.
        ASEG
        ORG 05600H
        JP INIT
        JP ALLOC
        JP FREE
        JP READ
        JP WRITE
        JP COUNT
INIT:   LD HL,0
        LD (LIMIT),HL
        LD HL,02E00H
        RET
ENTER:
        EXX
        LD HL,COPY
        LD DE,WIN
        LD BC,CEND-COPY
        LDIR
        EXX
        RET
COPY:   OUT (PORTM),A
        LDIR
        JR BACK
REV:    OUT (PORTM),A
        LDDR
BACK:   LD A,HOME
        OUT (PORTM),A
        RET
MOVE:   OUT (24),A
        LD BC,128
        JR COPY+2
CEND:
; 22 bytes gateway and 7 scratch fit the earlier 30-byte window.
POS EQU 0FF66H
SPAN EQU POS+2
KEY EQU POS+4
WHO EQU POS+6
; Sorted array. Carry at end, otherwise HL advances a record.
FETCH:  LD DE,(LIMIT)
        OR A
        SBC HL,DE
        ADD HL,DE
        SCF
        RET Z
GO:     LD DE,POS
SEVEN:  LD BC,7
FWD:    LD A,META
        CALL WIN
        OR A
        RET
ERR:    SCF
        RET
COUNT:  CALL ENTER
        LD HL,0
        EXX
        LD HL,0
CNT:    CALL FETCH
        JR C,TOTAL
        EXX
        LD DE,(SPAN)
        SBC HL,DE
        EXX
        JR CNT
TOTAL:  LD A,H
        OR L
        EXX
        CP 1
        RET
; First free gaps in ascending order. PHASE nonzero arms rollback.
ALLOC:  DEC A
        CP 127
        JR NC,ERR
        INC A
        LD (OWN),A
        LD (LEFT),BC
        CALL ENTER
        XOR A
        LD (PHASE),A
RETRY:  LD HL,0
        LD (BASE),HL
GAP:    PUSH HL
        CALL FETCH
        LD HL,(POS)
        LD DE,(BASE)
        JR NC,NEXT
        LD HL,0
        OR A
        SBC HL,DE
        JR DIFF
NEXT:   SBC HL,DE
        JR Z,SKIP
DIFF:
        DEC HL
        LD BC,(LEFT)
        DEC BC
        OR A
        SBC HL,BC
        INC BC
        JR NC,FITS
        ADD HL,BC
        LD B,H
        LD C,L
FITS:   LD A,(PHASE)
        OR A
        JR NZ,KNOWN
        LD (HANDLE),DE
KNOWN:  POP HL
        PUSH HL
        PUSH BC
        LD DE,(LIMIT)
        LD A,D
        CP CAP
        JR NC,FAIL
        EX DE,HL
        OR A
        SBC HL,DE
        LD B,H
        LD C,L
        JR Z,STORE
        ADD HL,DE
        DEC HL
        LD DE,7
        EX DE,HL
        ADD HL,DE
        EX DE,HL
        LD A,META
        CALL WIN+REV-COPY
STORE:  LD HL,(LIMIT)
        LD BC,7
        ADD HL,BC
        LD (LIMIT),HL
        POP HL
        LD (TAKE),HL
        LD HL,BASE
        LD DE,POS
        LDIR
        POP DE
        LD HL,POS
        CALL SEVEN
        LD HL,(LEFT)
        LD BC,(SPAN)
        SBC HL,BC
        JR Z,OK
        LD (LEFT),HL
        LD A,H
        OR L
        LD (PHASE),A
        PUSH DE
SKIP:   POP HL
        CALL FETCH
        JR C,UNDO
        EX DE,HL
        LD HL,(POS)
        LD BC,(SPAN)
        ADD HL,BC
        LD (BASE),HL
        EX DE,HL
        JP NC,GAP
UNDO:   LD A,(PHASE)
        OR A
        CALL NZ,REMOVE
        SCF
        RET
FAIL:   POP BC
        POP HL
        JR UNDO
OK:     LD HL,(HANDLE)
        RET
MATCH:  CALL FETCH
        RET C
        LD A,(OWN)
        LD B,A
        LD A,(WHO)
        XOR B
        JR NZ,MATCH
        PUSH HL
        LD HL,(KEY)
        LD DE,(HANDLE)
        SBC HL,DE
        POP HL
        JR NZ,MATCH
        RET
SETUP:  LD (OWN),A
        LD (HANDLE),HL
        JP ENTER
FREE:   CALL SETUP
REMOVE: LD HL,0
        CALL MATCH
        RET C
DELETE: LD DE,(LIMIT)
        PUSH HL
        EX DE,HL
        OR A
        SBC HL,DE
        LD B,H
        LD C,L
        LD HL,0FFF9H
        POP DE
        ADD HL,DE
        PUSH HL
        ADD HL,BC
        LD (LIMIT),HL
        POP HL
        EX DE,HL
        LD A,B
        OR C
        JR Z,FREED
        PUSH DE
        CALL FWD
        POP HL
        CALL MATCH
        JR NC,DELETE
FREED:  OR A
        RET
READ:   OR A
        JR IO
WRITE:  SCF
IO:     PUSH AF
        PUSH DE
        CALL SETUP
        LD HL,0
LOOK:   PUSH BC
        CALL MATCH
        POP BC
        JR C,BAD
        LD DE,(SPAN)
        LD A,D
        OR E
        JR Z,HIT
        PUSH HL
        LD H,B
        LD L,C
        SBC HL,DE
        EX DE,HL
        POP HL
        JR C,HIT
        LD B,D
        LD C,E
        JR LOOK
BAD:    POP DE
        POP AF
        SCF
        RET
HIT:    LD HL,(POS)
        ADD HL,BC
        POP DE
        POP BC
        LD A,D
        CP 090H
        JP C,ERR
        LD A,E
        ADD A,127
        LD A,D
        ADC A,0
        CP 0C0H
        JP NC,ERR
        LD A,H
        SRL L
        LD H,L
        LD L,0
        RR L
        BIT 0,C
        JR Z,FROM
        EX DE,HL
FROM:   CALL WIN+MOVE-COPY
        OR A
        RET
PHASE:  DB 0
LIMIT:  DW 0
LEFT:   DW 0
BASE:   DW 0
TAKE:   DW 0
HANDLE: DW 0
OWN:    DB 0
NOXS:   LD A,255
        LD L,A
        LD H,0
        LD B,H
        RET
        END
`

const layout = (src,rc,cap=7)=>{
let L={META:64,WIN:0xff4f,PORTM:rc?120:21,HOME:rc?50:0,CAP:cap}, pc=0x5600,T={},reg=x=>/^(A|B|C|D|E|H|L|HL|DE|BC|AF|\(HL\)|\(DE\))$/.test(x)
if(rc)src=src.split('ENTER:')[0]+'ENTER: RET\nWIN:\nCOPY:'+src.split('COPY:')[1].replace('MOVE:   OUT (24),A','MOVE: JR C,UPPER\n OUT (118),A\n JR MOVING\nUPPER: OUT (119),A\nMOVING:').replace('        LD A,H\n        SRL L',' LD A,L\n ADD A,A\n LD A,H\n RLA\n RES 7,L\n PUSH AF\n SRL L').replace('FROM:   CALL WIN','FROM: POP AF\n CALL WIN').replace('        LD HL,BASE\n        LD DE,POS\n        LD BC,7\n        LDIR\n        POP DE\n        LD HL,POS','        POP DE\n        LD HL,BASE').replace('        LD HL,BASE\n        LD DE,POS\n        LDIR\n        POP DE\n        LD HL,POS','        POP DE\n        LD HL,BASE').replace('        LD BC,(SPAN)\n        SBC HL,BC','        LD BC,(TAKE)\n        SBC HL,BC').replace('POS EQU 0FF66H','POS EQU 057F9H')
let val=x=>x.replace(/[()]/g,'').split(/(?=[+-])/).reduce((v,y)=>{let a=y.replace(/^[+-]/,'');return v+(y[0]=='-'?-1:1)*(L[a]??(a.endsWith('H')?parseInt(a,16):Number(a)))},0)
for(let line of src.split('\n')){
line=line.split(';')[0].trim()
if(line.includes(':')){let [label,rest]=line.split(':');L[label]=pc;line=rest.trim()}
if(!line)continue
if(line.includes(' EQU ')){let [k,v]=line.split(' EQU ');L[k]=val(v);continue}
let [op,p='']=line.split(/\s+/),[a,b]=p.split(','),n=1
if(/^(ASEG|ORG|END)$/.test(op))continue
if(op=='LD'){
let dst=reg(a),from=reg(b)
if(!dst||!from){let addr=dst?b:a,r=dst?a:b;n=addr.startsWith('(')?(/^(BC|DE)$/.test(r)?4:3):r.length==2?3:2}
}else if(/^(JP|CALL)$/.test(op))n=3
else if(/^(BIT|LDIR|LDDR|SRL|RR|RES|DW|OUT|JR|SBC)$/.test(op))n=2
else if(/^(XOR|OR|CP|AND)$/.test(op)&&!reg(a))n=2
if(/^(ADC|ADD)$/.test(op)&&!reg(b))n=2
T[pc]=[op,a,b,pc+n];pc+=n}
for(let [at,[op,a,b,next]] of Object.entries(T))if(op=='JR'&&(val(b||a)-next>127||val(b||a)-next< -128))throw Error('branch out of range '+at)
return {L,T,val,size:pc-0x5600}}
const machine = (src,rc,cap=7)=>{
let {T,L,val,size}=layout(src,rc,cap),m=new Uint8Array(65536),tab=new Uint8Array(16384),mem=new Uint8Array(8388608),R={A:0,B:0,C:0,D:0,E:0,H:0,L:0},alt={},Z=0,C=0,bank=-1,stack=[],pc,steps=0;
let addr=i=>bank==-1||i>=16384?[m,i]:bank==64?[tab,i]:[mem,bank*128+i];
let rd=i=>{if(bank>=0&&bank!=64&&i<(rc?16384:32768))return mem[bank*128+i];let [v,k]=addr(i);return v[k]},wr=(i,b)=>{if(bank>=0&&bank!=64&&i<(rc?16384:32768)){mem[bank*128+i]=b;return}let [v,k]=addr(i);v[k]=b}
function get(k,w=false){if(k in R)return R[k];if(k=='AF')return R.A*256+Z*64+C;if(['HL','BC','DE'].includes(k))return R[k[0]]*256+R[k[1]];if(k.startsWith('(')){let i=get(k.slice(1,-1));return rd(i)+(w?256*rd(i+1):0)}let u=val(k);if(!Number.isFinite(u))throw Error(k);return u}
function set(k,v,w=false){if(k in R)R[k]=v&255;else if(k=='AF'){R.A=v>>8;Z=+(!!(v&64));C=v&1}else if(['HL','BC','DE'].includes(k)){R[k[0]]=v>>8&255;R[k[1]]=v&255}else{let i=get(k.slice(1,-1));wr(i,v);if(w)wr(i+1,v>>8)}}
let cond=k=>!k||({C,NC:!C,Z,NZ:!Z})[k]
function call(op,a=0,hl=0,bc=0,de=40960){
pc=L[op];R.A=a;set('HL',hl);set('BC',bc);set('DE',de);stack=[-1];let limit=steps+1e7
while(pc!=-1){
if(++steps>limit)throw Error('stuck '+pc)
if(!rc&&pc>=L.WIN&&pc<L.WIN+L.CEND-L.COPY)pc=pc-L.WIN+L.COPY
let [o,x,y,n]=T[pc]||[];if(!o)throw Error('pc '+pc);pc=n
let t,i,v,b
switch(o){
case 'LD':set(x,get(y,['BC','HL','DE'].includes(x)),['BC','HL','DE'].includes(y));break
case 'PUSH':stack.push(get(x));break
case 'POP':set(x,stack.pop());break
case 'CALL':case 'JR':case 'JP':if(!y||cond(x)){if(o=='CALL')stack.push(pc);pc=val(y||x)}break
case 'RET':if(cond(x))pc=stack.pop();break
case 'EX':v=get(x);set(x,get(y));set(y,v);break
case 'EXX':for(let k of 'BCDEHL'){v=R[k];R[k]=alt[k]||0;alt[k]=v}break
case 'OUT':i=val(x);bank=i==L.PORTM?(R.A==L.HOME?-1:R.A):i==24?R.A*256:(R.A+(i-118)*256)*128;if(i!=L.PORTM)bank+=65536;break
case 'LDIR':case 'LDDR':{let step=o=='LDIR'?1:-1,from=get('HL'),to=get('DE'),len=get('BC')||65536;if(bank>=65536)bank-=65536;
if(len==128&&bank!=64&&bank!=-1){if(to>=0x9000)m.set(mem.subarray(128*bank+from,128*bank+from+128),to);else mem.set(m.subarray(from,from+128),128*bank+to)}else for(let q=0;q<len;q++)wr(to+step*q,rd(from+step*q));set('HL',from+len*step);set('DE',to+len*step);set('BC',0);break}
case 'OR':case 'XOR':R.A=o=='OR'?R.A|get(x):R.A^get(x);Z=+(R.A==0);C=0;break
case 'CP':t=R.A-get(x);Z=+(t==0);C=+(t<0);break
case 'INC':case 'DEC':set(x,get(x)+(o=='INC'?1:-1));if(x.length==1)Z=+(get(x)==0);break
case 'SBC':t=get(x)-get(y)-C;set(x,t);C=+(t<0);Z=+(get(x)==0);break
case 'ADC':case 'ADD':t=get(x)+get(y)+(o=='ADC'?C:0);set(x,t);C=+(t>(x=='A'?255:65535));if(x=='A')Z=+(R.A==0);break
case 'SCF':C=1;break
case 'RLA':t=R.A;R.A=(t*2+C)&255;C=t>>7;break
case 'RES':set(y,get(y)&~(1<<Number(x)));break
case 'BIT':Z=+(!(get(y)&(1<<Number(x))));break
case 'SRL':case 'RR':t=get(x);set(x,(t>>1)+(o=='RR'?128*C:0));C=t&1;Z=+(get(x)==0);break
default:throw Error(o)
}}
if(stack.length||bank!=-1)throw Error('stack');return [C,get('HL')]}
call('INIT');return {call,tab,m,mem,L,size}}
const transfer = (rc,num)=>{let {call,m,mem,tab}=machine(source,rc),n=65536/num;
function assert(ok,id){if(!ok)throw Error('failed '+rc+' '+num+' '+id)}
for(let j=0;j<num;j++)assert(call('ALLOC',j+1,0,n).join()==[0,j*n].join(),j)
assert(call('COUNT').join()=='0,0','full')
for(let op of ['WRITE','READ'])for(let i=0;i<65536;i++){let j=Math.floor(i/n);if(op=='WRITE'){m[40960]=i;m[40961]=i>>8;m.fill((i>>8)^i,40962,41088)}else m.fill(0,40960,41088)
assert(!call(op,j+1,j*n,i%n)[0],i)
if(op=='READ'){assert((m[40960]+256*m[40961])==i,i);for(let k=40962;k<41088;k++)assert(m[k]==((i^(i>>8))&255),i)}else assert(mem[128*i]+256*mem[128*i+1]==i,i)}
for(let j=0;j<num;j++)assert(!call('FREE',j+1,j*n)[0],j)
assert(call('COUNT').join()=='1,0','end')
return [rc,num,'pass']}
const capacity = rc=>{let {call,m,mem,tab}=machine(source,rc)
function need(x,id){if(!x)throw Error('failed '+rc+' '+id)}
tab[1792]=113
for(let j=0;j<256;j++)need(call('ALLOC',1,0,1).join()==[0,j].join(),j)
need(call('ALLOC',1,0,1)[0],'257')
need(call('COUNT').join()=='0,65280','count')
need(!call('FREE',1,0)[0],'release')
let snapshot=tab.slice(0,1785)
need(call('ALLOC',2,0,2)[0],'rollback')
need(snapshot.every((v,i)=>v===tab[i]),'same')
need(call('COUNT').join()=='0,65281','free')
need(tab[1792]==113,'guard')
need(call('ALLOC',2,0,1).join()=='0,0','reused')
need(call('FREE',1,0)[0],'wrong')
return [rc,'pass']}
function endpoints(rc) {
  const {call, m} = machine(source,rc)
  function expect(op,a,h,n,c,result) {
    const [carry,value]=call(op,a,h,n)
    if(carry!==c || (result!==undefined && result!==value)) throw Error(op)
  }
  expect('ALLOC',1,0,1,0,0)
  expect('ALLOC',2,0,65534,0,1)
  expect('ALLOC',3,0,1,0,65535)
  m[40960]=123
  expect('WRITE',3,65535,0,0)
  expect('FREE',3,65535,0,0)
  expect('FREE',1,0,0,0)
  expect('ALLOC',4,0,2,0,0)
  m[40960]=0
  expect('READ',4,0,1,0)
  if(m[40960]!==123) throw Error('fragment')
  expect('READ',4,0,2,1)
  expect('FREE',4,0,0,0)
  expect('COUNT',0,0,0,0,2)
  expect('FREE',2,1,0,0)
  expect('COUNT',0,0,0,1,0)
}

for (const rc of [false,true]) {
  const bytes=layout(source,rc).size
  if(bytes+(rc?7:0)>512) throw Error('slot')
  console.log(rc?'RC2014':'cpmsim', bytes, 'estimated code and state bytes')
  endpoints(rc)
  console.log('record limit and rollback', capacity(rc))
  for(const objects of [1,8]) console.log('payload', transfer(rc,objects))
}
