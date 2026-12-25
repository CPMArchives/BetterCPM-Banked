"""Offline size variants. Run from tools/studies after preparing the inputs."""
from pathlib import Path as P
import re,tempfile,contextlib
from check_banked_calls import assemble

def cut(s,*ranges):
 return '\n'.join(line for n,line in enumerate(s.split('\n'),1)
                  if not any(a<=n<=b for a,b in ranges))
def between(s,a,b):
 i=s.index(a)
 return s[:i]+s[s.index(b,i):]
def edit(s,old,new):
 assert old in s,old
 return s.replace(old,new,1)
def variant(lib,d,old,ops):
 for op in ops:
  label={'QUERY':'QCALL'}.get(op,op) if old else op
  if op!='MAP':
   j=next(l for l in d.splitlines() if l.startswith('JUMPS:'))
   d=edit(d,j,re.sub(r'\b'+label+r'\b','ERROR',j))
 if old:
  cuts=[]
  for op in ops:
   if op=='COPY':
    cuts.extend([(201,201),(206,206),(217,239),(254,261),(280,281),(291,299),(304,306),(328,330),(341,344),(455,455),(465,465)])
    lib=edit(lib,'        CALL DEBIT\n        LD HL,(POS)','ADVANCE: CALL DEBIT\n        LD HL,(POS)')
    lib=edit(lib,'        LD A,(VALUE)','OTHER:  LD A,(VALUE)')
   if op=='FILL':
    cuts.extend([(199,200),(280,290)])
    lib=edit(lib,'JR NZ,OTHER','JR NZ,DUP')
   if op=='TRANSFER':cuts.append((98,107))
   if op=='RESIZE':cuts.extend([(380,439),(462,463)])
   if op=='FREEALL':cuts.append((118,134))
   if op=='FREE':cuts.append((108,109))
   if op=='ALLOC':cuts.append((6,7))
   if op=='RESERVE':cuts.append((7,8))
   if op=='INFO':cuts.append((135,155))
   if op=='READ':cuts.extend([(177,178),(268,272)])
   if op=='WRITE':cuts.extend([(178,179),(275,279)])
   if op=='QUERY':d=between(d,'QCALL:','OPEN:')
   if op=='MAP':
    d=between(d,'        LD A,(ACTIVE)','        PUSH BC')
    d=edit(d,'        JR Z,OPEN','')
    d=between(d,'OPEN:','SHADOW:')
  if {'COPY','FILL'}<=set(ops):
   cuts.extend([(198,202),(273,274),(279,279)])
   lib=edit(lib,'        EX DE,HL\n        LD HL,(CUR)','PUT:    EX DE,HL\n        LD HL,(CUR)')
  lib=cut(lib,*cuts)
 else:
  cuts=[]
  for op in ops:
   cuts+=dict(PREDICT=[(1041,1192),(1216,1269)],OWNERS=[(848,849),(865,866),(885,912)],INFO=[(913,942)],QUERY=[(758,773)],TRANSFER=[(837,847)],FREE=[(755,757)],RESERVE=[(541,549)],READ=[(943,944),(946,946),(1005,1011)],WRITE=[(944,946),(995,995),(1005,1007),(1012,1016)],FREEALL=[(864,875)],ALLOC=[])[op]
  shift=2 if 'LD A,51' in d[:160] else 0
  d=cut(d,*[(a+shift,b+shift) for a,b in cuts])
  if 'FREEALL' in ops:d=edit(d,'ALLKEEP: LD DE,7','ALLSLOT: JR SURVEY\nALLKEEP: LD DE,7')
  if {'READ','WRITE'}<=set(ops):d=between(d,'        CALL NORMAL\n        RET C\n        CALL MEASURE','DIRTYD:')
 return lib,d

def measure(old,v,w):
 src=P('gen.py').read_text().split(" data,sym=asm('resident'")[0]
 ns={}
 exec(src+' return values(constants)+origin(0x800),library,dispatch,len(code)\n',ns)
 prefix,lib,d,overlay=ns['build_clients'](w,v=='rc','test')
 def build(ops):
  l,h=variant(lib,d,old,ops)
  data,sym=assemble(w,'z80asm','study',prefix+l+h+'        DB 0\n        END\n',2048)
  return len(data)-1+overlay,sym['DISPATCH']-sym['DATA0']
 base=build([])
 assert base==((1989 if v=="cp" else 2007,551) if old else (2998,163))
 print("Q6" if old else 'Q9',v,base)
 cases='ALLOC FREE READ WRITE RESERVE TRANSFER FREEALL INFO QUERY '.split()+('COPY FILL RESIZE MAP COPY+FILL COPY+FILL+RESIZE'.split() if old else 'OWNERS PREDICT READ+WRITE'.split())
 for name in cases:
  n,b=build(name.split('+'))
  print(name,base[0]-n,base[1]-b)
for old in (True,False):
 for v in ('cp','rc'):
  with tempfile.TemporaryDirectory() as w,contextlib.chdir(P('mpfit' if old else 'io-'+v+'-single-fit')/v):
   measure(old,v,P(w))
