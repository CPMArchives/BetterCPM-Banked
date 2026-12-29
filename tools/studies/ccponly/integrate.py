"""Experimental split default CCP. Use only on disposable stream.py outputs."""
import re
import subprocess
import sys
from binascii import crc_hqx
from pathlib import Path
from tempfile import TemporaryDirectory

from banked_ccp_media import views
from build_banked_commands import package
from check_banked_calls import assemble
from check_banked_cpx import SIZE, DISKDEFS


def link(w, old, symbols, source, rc, low, name, append=False):
    assert __debug__ and len(old) == 8694
    for key, value in dict(CCP_LOOP=0x1e85, CCP_DISPATCH=0x1e9e, ECP_FINAL=0x1ea8,
                           MP02=0x1ee1, V_EXPAND=0x381d, V_KIND=0x391e, V_VISIBLE=0x3ad0,
                           CCP_COUNT=0x3cf7, CCP_MCL=0x3df6, V_HEAD=0x3fbd).items():
        assert symbols[key] == value
    slot = bytearray(old)
    segment = bytearray(0x2000)

    def asm(tag, start, body, refs=None):
        names = set(re.findall(r'\b\w+\b', body))
        defined = set(re.findall(r'(?m)^(\w+)(?:\s+EQU|:)', body))
        prefix = ''.join(f'{k} EQU {v}\n' for k, v in sorted((refs or {}).items())
                         if k in names and k not in defined)
        text = f'        ASEG\n        ORG {start}\n{prefix}{body}\n        END\n'
        return assemble(w, 'z80asm', tag, text, start)

    def put(buf, addr, data, end):
        off = addr - (0x1e00 if buf is slot else 0x3200)
        assert off >= 0 and addr + len(data) <= end, (hex(addr), len(data))
        buf[off:off+len(data)] = data

    def switch(bank):
        if not rc:
            return f'LD A,{bank}\n        OUT (21),A'
        load = 'LD A,(03FF6H)' if bank else 'LD A,51'
        return f'{load}\n        OUT (121),A\n        LD A,{54 if bank else 50}\n        OUT (120),A'

    if rc:
        slot.append(55 if low else 63)
    # Identical opcodes at the same address in both mappings. Never touch
    # the stack between changing mapping and restoring the destination SP.
    gates = f"""ENTER2:
        DI
        {switch(2)}
        LD SP,02EB0H
        JP (HL)
SERVICE:
        LD (SAVED),SP
        EX AF,AF'
        {switch(0)}
        EX AF,AF'
        LD SP,070B0H
        CALL INDIRECT
        EX AF,AF'
        {switch(2)}
        EX AF,AF'
        LD SP,(SAVED)
        RET
INDIRECT:
        JP (IX)
SAVED:  DW 0
"""
    for incoming in (True, False):
        label = 'GET0' if incoming else 'PUT0'
        gates += f"""{label}:
        {"NOP" if incoming else "LD E,(HL)"}
        {switch(0)}
        {"LD E,(HL)" if incoming else "LD (HL),E"}
        {switch(2)}
        {"LD (HL),E" if incoming else "NOP"}
        INC HL
        DEC BC
        LD A,B
        OR C
        JR NZ,{label}
        RET
"""
    code, g = asm('gates', 0x381d, gates)
    for buf in (segment, slot):
        put(buf, 0x381d, code, 0x391e)
    # Redirect the PDS window in Bank 2 to avoid the live RSX rollback area.
    move = ''
    for incoming in (True, False):
        label = 'READPD' if incoming else 'WRITEPD'
        move += f"""{label}:
        LD HL,04EB0H
        LD BC,0250H
{label}BYTE:
        {"NOP" if incoming else "LD E,(HL)"}
        LD A,H
        ADD A,022H
        LD H,A
        {switch(0)}
        {"LD E,(HL)" if incoming else "LD (HL),E"}
        {switch(2)}
        LD A,H
        SUB 022H
        LD H,A
        {"LD (HL),E" if incoming else "NOP"}
        INC HL
        DEC BC
        LD A,B
        OR C
        JR NZ,{label}BYTE
        RET
"""
    data, pd = asm('window', 0x3920, move)
    for buf in (segment, slot):
        put(buf, 0x3920, data, 0x3990)
    assert 0x381d + len(code) <= 0x38a0
    # A key arrives during a suspended SERVICE call. Keep its stack and
    # return pointer intact, and never nest the general service gateway.
    keygate, kg = asm('keygate', 0x38a0, f"""KEYIN:
        LD (EDITSP),SP
        LD D,A
        {switch(2)}
        LD SP,02E50H
        JP 03600H
KEYOUT:
        {switch(0)}
        LD SP,(EDITSP)
        JP (HL)
EDITSP: DW 0""")
    for buf in (slot,segment):
        put(buf,0x38a0,keygate,0x391e)
    put(slot,0x20d8,asm('keyjump',0x20d8,'        JP KEYIN',kg)[0],0x20db)
    assert all(symbols[k] == v for k,v in dict(
        CCP_EDGET=0x20ce, CCP_EDWBOOT=0x2149, CCP_EDGRAPH=0x218d,
        HP03=0x2307, HP06=0x2338, CCP_EDUP=0x236e, CCP_CORE=0x2636,
        CCP_HEX=0x2688, CCP_PEEK=0x288a, MP14=0x2ab3).items())
    # The old history patch sites and MP14 remain available to the binder.
    runs = [(0x218d,0x2307),(0x233b,0x236e),(0x2636,0x2688),
            (0x288a,0x2ab3),(0x3990,0x3ad0)]
    table = ''
    for start,end in runs:
        put(slot,start,bytes(i & 255 for i in range(end-start)),end)
        table += f'        DW {start},{end-start}\n'
    check, _ = asm('check',0x20dc,"""        LD IX,RUNS
        LD A,(PHASE)
        LD D,A
REGION: LD L,(IX+0)
        LD H,(IX+1)
        LD C,(IX+2)
        LD B,(IX+3)
        LD E,0
VERIFY: LD A,(HL)
        XOR D
        CP E
        RET NZ
        LD A,(HL)
        CPL
        LD (HL),A
        INC HL
        INC E
        DEC BC
        LD A,B
        OR C
        JR NZ,VERIFY
        LD BC,4
        ADD IX,BC
        LD A,(IX+1)
        OR A
        JR NZ,REGION
        LD A,D
        CPL
        LD (PHASE),A
        LD E,A
        RET
PHASE:  DB 0
RUNS:
"""+table+"        DW 0")
    put(slot,0x20dc,check,0x2149)
    proxies = ''
    for target in ['V_ERROR','VA_ERROR','VA_INVALID','V_INVALID','V_PRINT','V_SPECIAL','BDOS']:
        proxies += target+':\n'
        if target == 'V_PRINT':
            proxies += '        LD A,H\n        ADD A,022H\n        LD H,A\n'
        if target in ('V_PRINT','V_SPECIAL'):
            proxies += '        PUSH HL\n        PUSH BC\n        CALL EXPORT\n        POP BC\n        POP HL\n'
        proxies += f'        LD IX,{symbols[target]}\n        CALL SERVICE\n'
        if target == 'V_SPECIAL':
            proxies += '        CALL IMPORT\n        SCF\n'
        proxies += '        RET\n'
    def section(a, b):
        return source[source.index(a+':'):source.index(b+':')]
    var = (section('V_READY','V_PRINT') + section('CCP_WORD','CCP_ECHO')
           + section('CCP_PSKIP','CCP_PFCB') + "CCP_KREM: DB 'REM'\n" + proxies)
    var = var.replace('V_KIND: DB 0','V_KIND EQU 0391EH')
    sync = ''
    for label, op in [('IMPORT','GET0'), ('EXPORT','PUT0')]:
        sync += f"""{label}:
        LD HL,03CF7H
        LD BC,255
        CALL {op}
        LD HL,0391EH
        LD BC,1
        CALL {op}
"""
        if label == 'IMPORT':
            sync += """        LD HL,03FBDH
        LD BC,57
        CALL GET0
        LD HL,V_OWNER+1
        LD A,(HL)
        SUB 022H
        LD (HL),A
        JP READPD
"""
        else:
            sync += '        JP WRITEPD\n'
    refs = dict(symbols, **g, **pd, **kg)
    refs.update(V_EDIT=0x4c00, V_EXPBUF=0x4c00, LY_PD2=0x50f4)
    v, vl = asm('variables', 0x4000, var+sync, refs)
    put(segment, 0x4000, v, 0x4c00)
    def call(addr):
        return f'LD IX,{addr}\n        CALL SERVICE'
    def svc(target):
        return call(symbols[target])
    # Preserve the original editing operations. The two history scratch
    # bytes used by word deletion are local, never patched by the binder.
    def branch(text):
        return re.sub(r'JR +((?:N?[CZ],)?CCP_ED\w+)', r'JP \1', text)
    decode = section('CCP_EDGET','CCP_EDWBOOT')
    decode = branch(decode[decode.index('        AND     07FH'):])
    paths = ['CCP_EDGET','CCP_EDDRAW','CCP_EDFIN','CCP_EDWBOOT','CCP_EDNEW',
             'CCP_EDPRINT','CCP_EDCLEAR','CCP_EDUP','CCP_EDDOWN']
    exits = ''
    for key in paths:
        exits += f'{key}: LD HL,{symbols[key]}\n        JP LEAVEKEY\n'
    edit = branch(section('CCP_EDGRAPH','CCP_EDUP'))
    helpers = """        PUSH DE
        LD HL,CCP_EDCUR
        LD BC,2
        CALL GET0
        LD HL,CCP_COUNT
        LD BC,1
        CALL GET0
        LD A,(CCP_COUNT)
        OR A
        JR Z,EMPTYKEY
        LD C,A
        CALL GET0
EMPTYKEY:
        POP DE
        LD A,D
"""
    endkey = """LEAVEKEY:
        PUSH HL
        LD HL,CCP_EDCUR
        LD BC,2
        CALL PUT0
        LD A,(CCP_COUNT)
        INC A
        LD C,A
        LD HL,CCP_COUNT
        CALL PUT0
        POP HL
        JP KEYOUT
"""
    if append:
        # Only a printable append at the live end can skip both line copies.
        # All control keys and all in-line edits retain the full path.
        helpers = helpers.replace('        LD A,(CCP_COUNT)', """        XOR A
        LD (QUICK),A
        POP DE
        PUSH DE
        LD A,D
        AND 07FH
        CP 32
        JR C,WHOLE
        CP 127
        JR Z,WHOLE
        LD A,(CCP_EDCUR)
        CP 127
        JR NC,WHOLE
        LD HL,CCP_COUNT
        CP (HL)
        JR NZ,WHOLE
        LD A,1
        LD (QUICK),A
        JR EMPTYKEY
WHOLE:  LD HL,CCP_DATA
        LD A,(CCP_COUNT)""")
        endkey = endkey.replace('        LD A,(CCP_COUNT)', """        LD A,(QUICK)
        OR A
        JR Z,PUBLISH
        LD HL,CCP_COUNT
        LD BC,1
        CALL PUT0
        LD HL,CCP_COUNT
        LD C,(HL)
        ADD HL,BC
        LD C,1
        CALL PUT0
        POP HL
        JP KEYOUT
PUBLISH:
        LD A,(CCP_COUNT)""")
    keyrefs = dict(refs, CCP_HTMP=0x35a0, CCP_HSKIP=0x35a1, QUICK=0x35a2)
    ops, ol = asm('editing',0x3300,edit+exits+endkey,keyrefs)
    put(segment,0x3300,ops,0x3593)
    keys,_ = asm('keys',0x3600,helpers+decode,dict(keyrefs,**ol))
    put(segment,0x3600,keys,0x381d)
    # All old monitor targets must remain below the local routing boundary.
    assert max(symbols[k] for k in ('CCP_GET','CCP_JUMP','CCP_GO','CCP_SAVE')) < 0x4600
    # The original monitor entry at 16F5h retires CPXs, then transfers
    # through DE. Supply a Bank 0 RET for handlers now owned by Bank 2.
    core = section('CCP_CORE','CCP_HEX')
    core = core.replace('        CALL    016F5H',"""        CALL    ROUTE""")
    core = core.replace('DW      CCP_PEEK','DW      READVIEW').replace(
        'DW      CCP_POKE','DW      WRITEVIEW')
    route = f"""ROUTE:
        LD A,D
        CP 046H
        JP C,FOREIGN
        PUSH DE
        LD DE,RETURN0
        CALL FOREIGN
        PUSH HL
        PUSH BC
        LD HL,CLDPTR
        LD BC,4
        CALL GET0
        POP BC
        POP HL
        POP DE
        CALL CCP_MINVOKE
        LD HL,CLDPTR
        LD BC,4
        JP PUT0
FOREIGN:
        LD IX,016F5H
        JP SERVICE
READVIEW: JP CCP_PEEK
WRITEVIEW: JP CCP_POKE
MONBYTE:
        LD IX,{symbols['MONBYTE']}
        JP SERVICE
MONPUT:
        PUSH BC
        PUSH DE
        LD B,0
        CALL PUT0
        POP DE
        POP BC
        LD HL,CCP_PBUF
        LD IX,{symbols['MONPUT']}
        JP SERVICE
CCP_ADDRERR:
        LD IX,{symbols['CCP_ADDRERR']}
        JP SERVICE
CCP_POSYNTAX:
        LD IX,{symbols['MP14']}
        JP SERVICE
"""
    # MP14 retains its cold-bound worker. Copy only the parser and display.
    monitor = core+section('CCP_HEX','CCP_MKTAIL')+section('CCP_PEEK','CCP_POSYNTAX')+route
    monitor = re.sub(r"JR +(Z,|C,)?CCP_POSYNTAX", r"JP \1CCP_POSYNTAX", monitor)
    monrefs = dict(refs, **vl)
    monrefs.update(RETURN0=symbols['CCP_HXBAD']+1)
    assert old[monrefs['RETURN0']-0x1e00] == 0xc9
    mon, ml = asm('mon',0x4600,monitor,monrefs)
    put(segment,0x4600,mon,0x4c00)
    assert len(v) <= 0x600
    print('editor',len(keys)+len(ops),'monitor',len(mon),'test bytes',sum(b-a for a,b in runs))
    loop = f"""TOP:
        {svc('ECP_RESUME')}
        {call(0x1eb0)}
DISPATCH:
        {svc('CCP_REM')}
        JP Z,TOP
        CALL IMPORT
        CALL V_EXPAND
        JR C,REJECT
        LD HL,CCP_COUNT
        LD A,(HL)
        INC A
        LD C,A
        LD B,0
        CALL PUT0
        JP FINAL
REJECT: CALL EXPORT
        {svc('CCP_VCANCEL')}
        JP TOP
FINAL:
        {call(0x1ed0)}
        JP Z,TOP
        {svc('CCP_ECHO')}
        JP Z,TOP
        {svc('CN_NORMAL')}
        JP C,TOP
        {svc('CCP_UPPER')}
        JP Z,TOP
        CALL CLASSIFY
        JR NZ,NORMAL
        CALL IMPORT
        CALL V_READY
        JP C,TOP
        CALL V_COMMAND
        PUSH AF
        CALL EXPORT
        POP AF
        JP C,TOP
NORMAL: LD A,(CCP_DATA)
        CP ':'
        JR Z,LOADCOM
        CP '.'
        JR Z,LOADCOM
        {svc('CCP_NAVIGATE')}
        JP C,TOP
        CALL CCP_CORE
        JP C,TOP
        LD DE,KEY
        LD C,6
        CALL CCP_WORD
        JR NZ,EXT
        {call(0x20dc)}
        JR NZ,DAMAGED
        LD A,E
        OR A
        LD E,'-'
        JR Z,RESULT
        LD E,'+'
        JR RESULT
DAMAGED: LD E,'!'
RESULT: LD C,2
        CALL BDOS
        JP TOP
KEY:    DB 'B2STAT'
EXT:
        {svc('CPX_DISPATCH')}
        JP C,TOP
LOADCOM:
        {svc('CCP_LOAD')}
        JP NC,TOP
        {svc('MP02')}
        JP TOP"""
    classify = """CLASSIFY:
        LD HL,CCP_COUNT
        LD BC,1
        CALL GET0
        LD A,(CCP_COUNT)
        OR A
        RET Z
        LD C,A
        CALL GET0
        LD DE,V_KVAR
        LD C,3
        CALL CCP_WORD
        RET Z
        LD DE,V_KALIAS
        LD C,5
        JP CCP_WORD"""
    classifier, cl = asm('classify',0x3b00,classify,monrefs)
    put(segment,0x3b00,classifier,0x3cf7)
    monrefs.update(cl)
    body, labels = asm('loop', 0x3200, loop, dict(monrefs, **ml))
    put(segment, 0x3200, body, 0x3300)
    for start, dest in [(0x1e85,'TOP'), (0x1e9e,'DISPATCH'), (0x1ea8,'FINAL')]:
        put(slot, start, asm('jump', start, f"        LD HL,{labels[dest]}\n        JP ENTER2",g)[0], start+6)
    put(slot, 0x1eb0, old[0x88:0x9e]+b'\xc9', 0x1ed0)
    put(slot, 0x1ed0, bytes.fromhex('3af73cb7c9'), 0x1ee1)
    cold = f"""        LD SP,070B0H
        LD DE,FILE
        LD C,15
        CALL 5
        INC A
        JR Z,FAIL
        LD A,'R'
        LD (MSG),A
        LD HL,09000H
NEXT:   LD (DEST),HL
        EX DE,HL
        LD C,26
        CALL 5
        LD DE,FILE
        LD C,20
        CALL 5
        OR A
        JR NZ,FAIL
        LD HL,(DEST)
        LD DE,128
        ADD HL,DE
        LD A,H
        CP 0B0H
        JR NZ,NEXT
        LD A,'C'
        LD (MSG),A
        LD DE,080H
        LD C,26
        CALL 5
        LD HL,0FFFFH
        LD DE,09000H
        LD BC,02000H
        CALL VCRC
        LD DE,{crc_hqx(segment,65535)}
        OR A
        SBC HL,DE
        JR NZ,FAIL
        LD HL,STAGE
        LD DE,0B800H
        LD BC,FINISH-STAGE
        LDIR
        JP 0B800H
STAGE:  DI
        {switch(2)}
        LD HL,09000H
        LD DE,03200H
        LD BC,02000H
        LDIR
        {switch(0)}
        JP CCP_ENTRY
FINISH:
FAIL:   LD DE,MSG
        LD C,9
        CALL 5
STOP:   JR STOP
MSG:    DB 'O B2 segment failed$'
DEST:   DW 0
FILE:   DB 1,'{name[:4]}    SYS'
        DW 0,0,0,0,0,0,0,0,0,0,0,0"""
    boot, _ = asm('cold', 0x3df6, cold, symbols)
    put(slot, 0x3df6, boot, 0x3fbd)
    put(slot, 0x1e00, bytes.fromhex('c3f63d'), 0x1e03)
    print(name, 'loop', len(body), 'variables', len(v), 'paired', len(code)+len(data), flush=True)
    return package(bytes(slot)), bytes(segment)


def build(root, out, w, append=False):
    if not __debug__ or out.resolve() == root.resolve():
        raise ValueError("Use assertions and a separate output tree")
    sources = {}
    for p in root.glob('*.mac'):
        s = p.read_text()
        code, syms = assemble(w,'z80asm','original',s,0x1e00)
        sources[package(code)] = code, syms, s
    (w/'diskdefs').write_text(DISKDEFS)
    for image in sorted(root.glob('*/*/drivea.dsk'))+list(root.glob('*/62/disks/drivea.dsk'))+list(root.glob('*/Banked-Boot.img')):
        dst = out/image.relative_to(root)
        dst.parent.mkdir(exist_ok=True, parents=True)
        rc = image.suffix == '.img'
        disk = bytearray(image.read_bytes())
        (w/'b').write_bytes(disk[:SIZE])
        original = disk[:131072]
        written = {}
        for i, view in enumerate(views(len(disk))):
            low = i == 1 or '62' in image.parts
            name = 'B2LO.SYS' if low else 'B2HI.SYS'
            old = bytes(original[p] for p in view)
            assert old in sources
            new, data = link(w, *sources[old], rc, low, name, append)
            (w/name).write_bytes(data)
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b',name,'0:'+name],cwd=w,check=True)
            disk[:SIZE] = (w/'b').read_bytes()
            for p, val in zip(view,new):
                assert written.setdefault(p,val) == val, hex(view.index(p)+0x1e00)
                disk[p] = val
            (w/'b').write_bytes(disk[:SIZE])
        dst.write_bytes(disk)


if __name__ == '__main__':
    if len(sys.argv)<3 or sys.argv[3:] not in ([],['--append']):
        raise SystemExit('integrate.py INPUT OUTPUT [--append]')
    with TemporaryDirectory() as td:
        build(Path(sys.argv[1]),Path(sys.argv[2]),Path(td),sys.argv[3:] == ['--append'])
