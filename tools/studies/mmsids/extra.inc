 from fdf_v1 import read_fdb,crc16
 fdb=getcom(b'DISK    FDB')
 read_fdb(bytes(fdb))
 for name in (b'MMF045  ',b'MMF055  '):
  j=next(k for k in range(128,128+64*fdb[8],64) if fdb[k:k+8]==name)
  pos=int.from_bytes(fdb[j+60:j+62],'little')
  if name.startswith(b'MMF045'):
   fdb[pos:pos+10]=bytes(i+100 for i in fdb[pos:pos+10])
  else:
   fdb[pos+fdb[pos:pos+16].index(16)]=17
 fdb[14:16]=bytes(2)
 fdb[14:16]=crc16(fdb).to_bytes(2,'little')
 read_fdb(bytes(fdb))
 i=next(i for i in range(directory,off,32) if a[i:i+12]==bytes(1)+b'DISK    FDB')
 for k in range(0,len(fdb),4096):
  block=int.from_bytes(a[i+16+k//2048:i+18+k//2048],'little')
  assert block in used
  pos=directory+block*4096
  chunk=fdb[k:k+4096]
  a[pos:pos+len(chunk)]=chunk
