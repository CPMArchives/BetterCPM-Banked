from pathlib import Path
def edit(name,*pairs):
 p=Path(name)
 s=p.read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s)
core=Path('ecp-test-core.mac').read_text()
term=core[core.index('; No terminating'):core.index('EFILENAME:')]
edit('ecp-test-core.mac',('        JP TERM\n',''),(term,''))
edit('ecp-test-reply.mac',('ORG 04A60H','ORG 04B80H\n'+term.rstrip()))
edit('patch.py',('ECP_TERM=0x4997','ECP_TERM=0x4b80'),('0x4a60, core','0x4a38, core'),('0x4a60','0x4b80'),('04A60H','04B85H'),('0x4b00, reply','0x4c00, reply'),('        reply, _ =',"""        self.place('file-workspace', 0x4a38, 0x4b00, bytes(199))
        reply, _ ="""))
edit('source/src/banked/files.mac',('FCB:    DS 36,0\nDMAREC: DS 128,0\n        DS 35,0','FCB EQU 04A38H\nDMAREC EQU FCB+36'))
