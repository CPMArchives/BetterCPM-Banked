import struct,itertools,os
def table():
 rows=[]
 def emit(op,flags=0,a=0,b=0,n=0,v=0):
  rows.append('        DB '+','.join(map(str,struct.pack('<BBBIII',op,flags,v,a,b,n))))
 size=140000
 data=bytearray(size)
 emit(0,n=size)
 def verify(start=0,end=size):
  for v,g in itertools.groupby(data[start:end]):
   count=len(list(g))
   while count:
    piece=min(8192,count)
    emit(2,a=start,n=piece,v=v)
    start+=piece
    count-=piece
  assert start==end
 def fill(a,n,v):
  ok=a+n<=size
  emit(4,int(not ok),a,0,n,v)
  if ok:data[a:a+n]=bytes([v])*n
 def copy(a,b,n):
  ok=max(a,b)+n<=size
  emit(5,int(not ok),a,b,n)
  if ok:data[b:b+n]=data[a:a+n]
 fill(0,size,31)
 fill(123,65535,65)
 fill(71111,65536,93)
 fill(257,65537,127)
 fill(65530,17,19)
 verify()
 copy(7,36,131073)
 verify()
 copy(36,7,131073)
 verify()
 copy(0,65536,65536)
 copy(131,132,65537)
 copy(128,128,65535)
 verify()
 fill(size,0,3)
 copy(size,size,0)
 fill(size-65535,65536,4)
 copy(0,size-65535,65536)
 copy(size-65535,0,65536)
 for bad in (0x800000,0x1000000,0xffffffff):
  fill(0,bad,1)
  copy(0,128,bad)
 verify()
 emit(1)
 size=1048576
 data=bytearray(size)
 emit(0,n=size)
 fill(0,size,81)
 fill(65535,3,29)
 fill(524289,257,93)
 fill(size-1,1,7)
 emit(254)
 emit(0,n=size)
 fill(0,size,144)
 emit(254)
 emit(5,n=size,v=1)
 emit(254)
 verify(0,size)
 emit(1)
 emit(254)
 emit(1)
 emit(255)
 print('case rows',len(rows),flush=True)
 return '\n'.join(rows)
