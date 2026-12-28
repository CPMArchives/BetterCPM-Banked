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


def link(w, old, symbols, source, rc, low, name):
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
        upper = (55 if low else 63) if bank else 51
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
    # Fill the vacated command body with a recognisable independent allocation.
    put(slot, 0x3990, bytes(range(256))+bytes(range(64)), 0x3ad0)
    assert 0x381d + len(code) <= 0x38a0
    check, _ = asm('check', 0x38a0, """        LD HL,03990H
        LD BC,320
        LD A,(PHASE)
        LD D,A
        LD E,0
VERIFY: LD A,(HL)
        XOR D
        CP E
        RET NZ
        INC HL
        INC E
        DEC BC
        LD A,B
        OR C
        JR NZ,VERIFY
        LD A,D
        CPL
        LD (PHASE),A
        LD D,A
        LD HL,03990H
        LD BC,320
        LD E,0
FILL:   LD A,D
        XOR E
        LD (HL),A
        INC HL
        INC E
        DEC BC
        LD A,B
        OR C
        JR NZ,FILL
        LD E,D
        RET
PHASE:  DB 0""")
    assert 0x3920+len(data) <= 0x3990
    put(slot, 0x38a0, check, 0x391e)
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
    refs = dict(symbols, **g, **pd)
    refs.update(V_EDIT=0x4c00, V_EXPBUF=0x4c00, LY_PD2=0x50f4)
    v, vl = asm('variables', 0x4000, var+sync, refs)
    put(segment, 0x4000, v, 0x4c00)
    def call(addr):
        return f'LD IX,{addr}\n        CALL SERVICE'
    def svc(target):
        return call(symbols[target])
    loop = f"""TOP:
        {svc('ECP_RESUME')}
        {call(0x1eb0)}
DISPATCH:
        {svc('CCP_REM')}
        JP Z,TOP
        CALL IMPORT
        CALL V_EXPAND
        PUSH AF
        CALL EXPORT
        POP AF
        JP NC,FINAL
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
        CALL IMPORT
        CALL V_READY
        JP C,TOP
        CALL V_COMMAND
        PUSH AF
        CALL EXPORT
        POP AF
        JP C,TOP
        LD A,(CCP_DATA)
        CP ':'
        JR Z,LOADCOM
        CP '.'
        JR Z,LOADCOM
        {svc('CCP_NAVIGATE')}
        JP C,TOP
        {svc('CCP_CORE')}
        JP C,TOP
        LD DE,KEY
        LD C,6
        CALL CCP_WORD
        JR NZ,EXT
        {call(0x38a0)}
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
    body, labels = asm('loop', 0x3200, loop, dict(refs, **vl))
    put(segment, 0x3200, body, 0x381d)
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


def build(root, out, w):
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
            new, data = link(w, *sources[old], rc, low, name)
            (w/name).write_bytes(data)
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','b',name,'0:'+name],cwd=w,check=True)
            disk[:SIZE] = (w/'b').read_bytes()
            for p, val in zip(view,new):
                assert written.setdefault(p,val) == val, hex(view.index(p)+0x1e00)
                disk[p] = val
            (w/'b').write_bytes(disk[:SIZE])
        dst.write_bytes(disk)


if __name__ == '__main__':
    with TemporaryDirectory() as td:
        build(Path(sys.argv[1]),Path(sys.argv[2]),Path(td))
