 used={int.from_bytes(a[i+k:i+k+2],'little') for i in range(directory,off,32) if a[i]!=229 for k in range(16,32,2)}
 blocks=[]
 def put(name,content):
  for ext,start in enumerate(range(0,len(content),32768)):
   row=next(i for i in range(directory,off,32) if a[i]==229)
   chunk=content[start:start+32768]
   count=(len(chunk)+127)//128
   a[row:row+32]=bytes(32)
   a[row+1:row+12]=name
   a[row+12]=ext*2+(count>128)
   a[row+15]=(count-1)%128+1
   for k in range(0,len(chunk),4096):
    number=next(i for i in range(8,2000) if i not in used)
    used.add(number)
    if name==b"FDFTEST IMG":blocks.append(number)
    struct.pack_into('<H',a,row+16+2*(k//4096),number)
    pos=directory+4096*number
    a[pos:pos+4096]=chunk[k:k+4096].ljust(4096,bytes(1))
 from fdf_format import select_fdf
 fmt=select_fdf(Path(os.environ['REPO'])/'metadata/DISK.FDF','MMF055')
 image=bytearray(fmt.image_bytes)
 for track in range(80):
  for logical,physical in enumerate(fmt.raw_record_map()):
   pos=(track*32+physical)*128
   image[pos:pos+2]=bytes([track,logical])
 put(b'FDFCHECKCOM',Path('probe.bin').read_bytes())
 put(b'FDFTEST IMG',image)
 # Run the mapper with the XSUB script still pending.
 entry=next(i for i in range(directory,off,32) if a[i:i+12]==bytes(1)+b'ASK     SUB')
 pos=directory+4096*int.from_bytes(a[entry+16:entry+18],'little')
 script=a[pos:pos+128]
 assert script.startswith(b'XSUB\r\nASK\r\n') and script[-10:]==bytes([26])*10
 a[pos:pos+128]=script.replace(b'XSUB\r\n',b'XSUB\r\nFDFCHECK\r\n',1)[:128]
