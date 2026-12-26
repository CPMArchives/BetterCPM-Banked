 def getcom(name):
  i=next(i for i in range(directory,off,32) if a[i:i+12]==bytes(1)+name)
  data=bytearray()
  for k in range(i+16,i+32,2):
   j=int.from_bytes(a[k:k+2],'little')
   if j:data+=a[directory+j*4096:directory+(j+1)*4096]
  return data[:a[i+15]*128]
 config=getcom(b'CONFIG  COM')
 pattern=bytes.fromhex('11a494dd4637c57e23e5')
 assert config.count(pattern)==1
 hook=config.index(pattern)
 writer=Path('writer.bin').read_bytes()
 config[hook:hook+3]=struct.pack('<BH',205,len(config)+256)
 assert len(config)+256+len(writer)<0x4000
 print('CONFIG hook, writer, end',hex(hook+256),len(writer),hex(len(config)+256+len(writer)),flush=True)
 put(b'CFGIDS  COM',config+writer)
 put(b'VECTORS COM',Path('vectors.bin').read_bytes())
