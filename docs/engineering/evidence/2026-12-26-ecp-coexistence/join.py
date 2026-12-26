from pathlib import Path
p=Path('source/src/ccp/ccp.mac')
s=p.read_text()
s=s[:s.index('CCP_BUFFER:')]+"""CCP_BUFFER EQU 01D00H
CCP_COUNT EQU 01D01H
CCP_DATA EQU 01D02H
CCP_PBUF EQU 01D81H
CCP_RAW EQU 01D81H
        DS 256,0
"""+s[s.index('CCP_MCL:'):]
p.write_text(s)
p=Path('source/tools/build_banked.py')
s=p.read_text().replace('        self.ecp_build(g)',"""        self.place('shell-line', 0x1d00, 0x1e00, bytes([127])+bytes(255))
        self.ecp_build(g)""")
p.write_text(s)
p=Path('shell/hook.mac')
p.write_text(p.read_text().replace('03CF6H','03CF7H'))
p=Path('shell/build.py')
p.write_text(p.read_text().replace("'A0:BIG;ECHO '","'runmax;ECHO '"))
p=Path('shell/patch.py')
s=p.read_text()
s=s[:s.index('    dual=')]+s[s.index('    c=memoryview'):]
s=s[:s.index('    assert bytes(c[0x1ef6')]+"""    assert not any(c[0x1ef7:0x1ff7])
    assert bytes(c[0x4d:0x4f])==bytes.fromhex('81ff')
"""+s[s.index('    hook=Path'):]
s=s.replace("Path('hook.bin')","Path('shell/hook.bin')").replace("Path('manager.bin')","Path('shell/manager.bin')").replace('c3f63c','c3f73c').replace('0x1ef6','0x1ef7')
s=s[:s.index('    assert len(moved)')]+"""    assert not binascii.crc_hqx(c,65535)
    manager(disk,0x8000,70528)
"""+s[s.index('    path.write_bytes'):]
p.write_text(s)
