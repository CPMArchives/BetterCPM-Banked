from pathlib import Path
def change(name,a,b):
    p=Path(name)
    s=p.read_text()
    assert s.count(a)==1,(name,a)
    p.write_text(s.replace(a,b))
s=Path('owner.mac').read_text()
s=s.replace('SUBMIT: BIT 7,(IX+83)\n        JR NZ,ERRNZ','SUBMIT: BIT 7,(IX+83)\n        JR NZ,ROUTE')
s=s[:s.index('DELIVER:')]+"""ROUTE:  LD DE,0ABCDH
        LD H,(IX+0)
        INC H
        LD L,128
        JP (HL)
        NOP
        NOP
DELIVER: LD A,(IX+2)
        OR A
        JR Z,ERRZ
        DEC (IX+2)
        END
"""
Path('manager.mac').write_text(s)
p=Path('one.mac')
s=p.read_text().replace('        CP 128\n','''        CP 134
        JR Z,BUMP
        CP 135
        JR NZ,OLD
        LD L,4
        LD L,(HL)
        RET
BUMP:   LD L,4
        INC (HL)
        LD L,(HL)
        RET
OLD:    CP 128
''',1)
p.write_text(s.split('        END')[0]+'        DS 308-$,0\n'+Path('control.mac').read_text())
p=Path('patch.py')
s=p.read_text().replace("bytes.fromhex('0d94')","bytes.fromhex('92cb')")
s=s[:s.index('    assert len(overlay)')]+"""    assert len(overlay)==131 and overlay.count(b'\\xcd\\xab')==2
    b[0x80:0x103]=overlay.replace(b'\\xcd\\xab',bytes(b[0xc2:0xc4]))
"""+s[s.index('    disk[rec+913:'):]
p.write_text(s)
p=Path('build.py')
s=p.read_text()
i=s.index('for name,ident')
s=s[:i]+"""
def owner(seq,action,ok=True,page=57):
    emit('LD HL,'+str(131+256*page),'LD (PACKET),HL','LD HL,'+str(seq),'LD (PACKET+2),HL',
        'LD A,'+str(action),'LD (PACKET+4),A','LD B,7','LD C,240','LD DE,PACKET','CALL 5','OR A',
        'JP NZ,FAIL' if ok else 'JP Z,FAIL')
def callback(sub,want=True):
    emit('LD B,'+str(sub),'LD C,240','LD DE,134','CALL 5','OR A','JP NZ,FAIL' if want else 'JP Z,FAIL')
for name in ['FIRST','NEXT','DROP','LAST','FREE','AGAIN']:
    start()
    lookup('FR')
    if name=='FIRST':
        owner(0,1,False)
        owner(2,1,False)
        owner(1,1)
        owner(1,1,False)
        callback(5)
        callback(5,False)
        op(135,0)
        owner(1,2)
        owner(1,2)
    if name=='NEXT':
        callback(6)
        op(135,1)
        callback(6,False)
        owner(1,1,False)
        owner(2,1)
        callback(5)
        owner(1,2,False)
        owner(2,2,False,60)
        callback(6)
        op(135,2)
    if name=='DROP':
        owner(2,2)
        owner(2,2)
    if name=='LAST':
        mgmt(3)
        owner(3,1)
        owner(3,2)
        owner(3,2)
    if name=='FREE':mgmt(4)
    if name=='AGAIN':
        owner(1,1,True,60)
        owner(1,2,False,57)
        owner(1,2,True,60)
    say(name+' CHECKED')
    finish(name)
"""+s[i:]
s=s.replace('if depth==1:mgmt(3)','if depth==1:owner(4,1)').replace('if depth==1:mgmt(4)','if depth==1:owner(4,2)')
s=s.replace("say('COPY REFUSED')","""say('COPY REFUSED')
        owner(3,2,False)
        callback(5)
        callback(6)
        op(135,3)
        op(0,253)
        say('STALE REFUSED CALLBACK 3')""")
p.write_text(s)
p=Path('run.py')
s=p.read_text().replace('BetterCPM-Banked-1.1-Standalone/Banked-Boot.img','live/Banked-Boot.img').replace('expected=',"if not rom and k==63:source=ROOT/'live/disks/drivea.dsk'\nexpected=",1)
s=s.replace('0db9054dfc6a7d6a00f845f484ad8ac1354594399c3c1cc52578eac83c41909f','e66890b8e097ef2aba5255b2c2ac3e2ca3cba1ece6a41144afbfa845aa5c611f').replace('1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44','a04b67695622c9ce3f75c0834c3be08104c5bb0a24189992b9d3179ae3cea3e3')
s=s.replace("'PACK.COM']","'PACK.COM','FIRST.COM','NEXT.COM','DROP.COM','LAST.COM','FREE.COM','AGAIN.COM']")
s=s.replace("'COPY REFUSED','VIEW SAVED","'COPY REFUSED','STALE REFUSED CALLBACK 3','VIEW SAVED")
s=s[:s.index('    suite=')]+"""    load=('rsx load one',['RSX updated'])
    busy=('rsx unload xone',['RSX rejected'])
    end=('rsx unload xone',['RSX updated'])
    def step(n):return (n,[n.upper()+' CHECKED'])
    memory=('mmsfree',['Free bytes %08Xh'%(244992 if rom else 122240)])
    suite=[ver]
    if rom and k==63:
        suite.extend([('assign m:=md0:',['M:=MD0:0']),('assign m:=',['M:=']),('mmsinit',['MMS active'])])
    if rom and k==62:suite.append(('mmsfree',['MMS unavailable']))
    if k==63:suite.append(memory)
    suite.extend([load,step('first'),busy,step('next'),busy,step('drop'),step('last'),busy,step('free'),
        ('menu;rsx unload xone',[chain[0],'RSX rejected',*chain[1:]]),end,
        load,step('again'),end,('rsx load plain',['RSX updated']),('test',['ORDINARY COPY PASS']),
        ('rsx unload xtst',['RSX updated']),(big,[bigmark]),ver])
    if k==63:suite.append(memory)
"""+s[s.index('    for cmd,markers'):]
s=s[:s.index("    assert t.data.count")]+"""    assert t.data.count(b'VERIFIED 36 POP')==3
    assert t.data.count(bigmark.encode())==2
    assert t.data.count(b'RSX rejected')==4
"""+s[s.index("    print('PASS'"):]
p.write_text(s.replace('45 if rom else 4','90 if rom else 8'))
change('hook.mac','        ORG 03CF6H','''        ORG 03CF6H
        JR LIVE
        LD HL,01C00H
        LD DE,00204H
        LD B,2
        CALL 01180H
        JP NZ,01EFCH
        LD DE,01C00H
        LD BC,256
        LD HL,0FFFFH
        CALL 01199H
        LD A,H
        OR L
        JP NZ,01EFCH
        JP 01C00H
LIVE:''')
p=Path('patch.py')
s=p.read_text()
i=s.index('    assert bytes(c[0x1ef6:')
j=s.index('    # Reviewed',i)
s=s[:i]+'''    stage=None
    if c[0x1ef8]==0x21:
        import os,subprocess
        root=Path(os.environ['SHELL_LAB'])
        early='MRECOVER' if dual else 'MMSINIT'
        guard=(root/'repo/src/banked/mms/guard.inc').read_text().replace('@FCB@',early.ljust(8)+'COM').replace('@CMD@',early).replace('@TAG@','MFR1' if dual else 'MFC1')
        def assemble(addr,count):
            Path('guardtmp.mac').write_text(f"        ASEG\\n        ORG {addr}\\nCCP_STARTUP EQU 01EFCH\\nCCP_COUNT EQU {count}\\nBDOS EQU 5\\n"+guard+"\\n        END\\n")
            subprocess.run(['z80asm','-fb','-oguardtmp.bin','guardtmp.mac'],check=True)
            return Path('guardtmp.bin').read_bytes()
        check=assemble(0x3cf8,0x3cf7)
        assert c[0x1ef8:0x1ff6]==check.ljust(254,bytes(1))
        new=assemble(0x1c00,0x1d01)
        assert len(new)<=256 and c[0x2040:0x2140]==bytes(256)
        stage=new.ljust(254,bytes(1))
        stage+=struct.pack('>H',binascii.crc_hqx(stage,65535))
        c[0x1ef8:0x1ff6]=bytes(254)
    else:
        assert c[0x1ef6:0x1ff6]==bytes([127])+bytes(255)
'''+s[j:]
p.write_text(s)

p=Path('patch.py')
s=p.read_text().replace('manager(disk,0x8000,70528)','manager(disk,0x8000,70528,stage=stage)').replace('rec,split=False','rec,split=False,stage=None')
s=s.replace('    b=memoryview(disk)', '''    if stage:
        assert disk[0x9b80:0x9c80]==bytes(256)
        disk[0x9b80:0x9c80]=stage
    b=memoryview(disk)''')
p.write_text(s)
change('run.py','t.expect(PROMPT,75)','t.expect(PROMPT,90 if rom else 6)')
