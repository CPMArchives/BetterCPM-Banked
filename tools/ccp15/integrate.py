"""Link the released split default CCP. Use only on disposable driver staging trees."""
import os
import re
import struct
from binascii import crc_hqx
from pathlib import Path

from build_banked_commands import package
from check_banked_calls import assemble


def link(w, old, symbols, source, rc, low, name, append=False, narrow=False):
    assert __debug__ and len(old) == 8694
    if os.getenv("BCPM_DIRECT") != "1":
        raise ValueError("1.5.1 requires the released direct-state CCP layout")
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

    # Track actual writes separately for the two physical banks. Refuse
    # collisions with live scratch even where the assembler emits no payload.
    used={0:[],
          2:[(0x3990,0x3a90),(0x3df6,0x3ef6),(0x4eb0,0x5100)]}
    def put(buf, addr, data, end):
        off = addr - (0x1e00 if buf is slot else 0x3200)
        assert off >= 0 and addr + len(data) <= end, (hex(addr), len(data))
        bank=0 if buf is slot else 2
        stop=addr+len(data)
        assert off+len(data)<=len(buf)
        for lo,hi in used[bank]:
            if lo<stop and addr<hi:
                raise ValueError(f'Bank {bank} overlap {addr:04X}-{stop:04X} with {lo:04X}-{hi:04X}')
        used[bank].append((addr,stop))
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
    if narrow:
        # The only supported production owner in this Banked profile is
        # 256 bytes. Use the full path for any different capacity.
        setup_pd = """        LD HL,04EB0H
        LD BC,0250H"""
        for i,address in enumerate((0x4b40,0x4b43)):
            move=move.replace(setup_pd,f'        CALL {address}',1)
        limits,_=asm('limits',0x4b40,"""        JP INBOUND
        JP OUTBOUND
INBOUND: LD BC,268
        JR DOMAIN
OUTBOUND: LD BC,256
DOMAIN: LD HL,(V_CAP)
        DEC H
        LD A,H
        OR L
        LD HL,04FF4H
        RET Z
        LD HL,04EB0H
        LD BC,0250H
        RET""",symbols)
        put(segment,0x4b40,limits,0x4c00)
    mode=os.getenv('BCPM_TRANSFER','checkpoint')
    assert mode in ('full','register','selective','checkpoint')
    data, pd = asm('window', 0x3920, move)
    for buf in (segment, slot):
        if mode=="full": put(buf, 0x3920, data, 0x3990)
    assert 0x381d + len(code) <= 0x38a0
    # A key arrives during a suspended SERVICE call. Keep its stack and
    # return pointer intact, and never nest the general service gateway.
    keygate, kg = asm('keygate', 0x38a0, f"""INITIN: LD E,1
        JR KSWITCH
KEYIN:  LD E,0
KSWITCH:
        LD (EDITSP),SP
        LD D,A
        {switch(2)}
        LD SP,02E50H
        JP 03600H
KEYOUT:
        {switch(0)}
        LD SP,(EDITSP)
        JP (HL)
EDITSP: DW 0
PAINTCALL:
        LD (PAINTSP),SP
        {switch(0)}
        LD SP,(EDITSP)
        CALL INDIRECT
        EX AF,AF'
        {switch(2)}
        EX AF,AF'
        LD SP,(PAINTSP)
        RET
PAINTSP: DW 0""",g)
    for buf in (slot,segment):
        put(buf,0x38a0,keygate,0x38f8)
    put(slot,0x20d8,asm('keyjump',0x20d8,'        JP KEYIN',kg)[0],0x20db)
    assert all(symbols[k] == v for k,v in dict(
        CCP_EDGET=0x20ce, CCP_EDWBOOT=0x2149, CCP_EDGRAPH=0x218d,
        HP03=0x2307, HP06=0x2338, CCP_EDUP=0x236e, CCP_CORE=0x2636,
        CCP_HEX=0x2688, CCP_PEEK=0x288a, MP14=0x2ab3).items())
    # The binder consumes both fixup counts before reading MF_DESC.
    # Keep its final IX unchanged. Patch one data pointer and three work sites.
    assert old[0x44:0x47] == bytes.fromhex('113f1e')
    assert symbols['MF_DESC']==0x3c8d
    hdr=struct.pack('<HBHB3H',0x38f8-0x1e00,1,0x38fa-0x1e00,3,
                    *(symbols[f'HP0{i}']+1-0x1e00 for i in range(3)))
    put(slot,0x1e45,struct.pack('<H',0x3c8d-len(hdr)-0x1e00),0x1e47)
    put(slot,0x3c8d-len(hdr),hdr,0x3c8d)
    put(slot,0x38f8,struct.pack('<HH',0,symbols['LY_HIST']),0x38fc)
    put(slot,0x23a9,asm('first',0x23a9,'        XOR A\n        JP KEYIN',kg)[0],0x23ad)
    # Keep MP07 and history initialization outside the public line buffer.
    # The active replacement reader retains its published 298Ah origin.
    assert symbols['MP07'] == 0x248d and symbols['CCP_HINIT'] == 0x2490
    put(slot,0x255d,old[0x248d-0x1e00:0x2490-0x1e00],0x2560)
    # The binder's private-worker fixup must follow the moved operand.
    fixup=symbols['CCP_COUNT']-17*2+7*2
    assert old[fixup-0x1e00:fixup-0x1e00+2] == struct.pack('<H',0x248e-0x1e00)
    put(slot,fixup,struct.pack('<H',0x255e-0x1e00),fixup+2)
    put(slot,0x2560,asm("initjump",0x2560,"        JP INITIN",kg)[0],0x2563)
    # Both original callers belong to reclaimed editor/history bodies.
    # Refuse any newly retained caller rather than leaving an old jump live.
    callers=[0x1e00+i for i in range(len(old)-2)
             if old[i:i+3] == bytes.fromhex('cd9024')]
    assert callers == [0x2374,0x24f6], callers
    runs = [(0x218d,0x23a9),(0x23ad,0x243f),(0x245c,0x248d),(0x2493,0x2566),
            (0x2636,0x2688),(0x288a,0x2ab3),(0x3990,0x3ad0),
            (0x3c3f,0x3c8d-len(hdr))]
    direct_state=os.getenv('BCPM_DIRECT')=='1'
    if direct_state:
        used[0].append((0x298a,0x2a8a))
        put(slot,0x245c,bytes(257),0x255d)
        assert runs.pop(0)==(0x218d,0x23a9)
        runs.remove((0x3990,0x3ad0))
        runs.remove((0x23ad,0x243f))
        exchange,_=asm('exchange',0x23ad,Path(__file__).with_name('exchange.inc').read_text())
        put(slot,0x23ad,exchange,0x243f)
        put(slot,0x218d,bytes(512),0x23a9)
        service,_=asm('state',0x3990,Path(__file__).with_name('state.inc').read_text())
        put(slot,0x3990,service,0x3ad0)
        runs.remove((0x288a,0x2ab3))
        runs.remove((0x2493,0x2566))
        runs.remove((0x245c,0x248d))
        front,fl=asm('front',0x288a,Path(__file__).with_name('frontend.inc').read_text(),symbols)
        put(slot,0x288a,front,0x298a)
        # Preserve both addresses documented for trusted replacement readers:
        # 298Ah active record and 2A0Ah staging record, 128 bytes each.
        # Split the installer only at existing control-flow boundaries.
        runs.remove((0x2636,0x2688))
        runs.remove((0x3c3f,0x3c8d-len(hdr)))
        installer=Path(__file__).with_name('install.inc').read_text()
        before,after=installer.split('        LD HL,0FFFFH\n')
        validate,helpers=after.split('USER:')
        user,fetch=helpers.split('FETCH:')
        entry,_=asm('installer-entry',0x3c3f,
                     before+'        JP VALIDATE\nUSER:'+user,
                     {**symbols,**fl,'VALIDATE':0x2636,'FETCH':0x2a8a})
        verify,_=asm('installer-validate',0x2636,
                     '        LD HL,0FFFFH\n'+validate,{**symbols,**fl})
        read,_=asm('installer-fetch',0x2a8a,'FETCH:'+fetch,{**symbols,**fl})
        assert (len(entry),len(verify),len(read))==(53,64,37)
        put(slot,0x3c3f,entry,0x3c8d-len(hdr))
        put(slot,0x2636,verify,0x2688)
        put(slot,0x2a8a,read,0x2ab3)
        # Retain diagnostics only in the remaining genuinely unowned tails.
        runs.extend([(0x3c3f+len(entry),0x3c8d-len(hdr)),
                     (0x2636+len(verify),0x2688),
                     (0x2a8a+len(read),0x2ab3)])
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
    if mode!='full':
        from transfer import emit
        pd=emit(asm,put,slot,segment,switch,{**symbols,**g,**kg},rc,mode)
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
    fast=mode in ('selective','checkpoint')
    if fast:
        # Expansion reads only the entered line. Keep the original import
        # for VAR and ALIAS because they require the raw spelling as well.
        sync += '''EXPIN:  LD HL,03CF7H
        LD BC,1
        CALL GET0
        LD A,(CCP_COUNT)
        OR A
        JR Z,HEADER
        LD C,A
        CALL GET0
HEADER: LD HL,03FBDH
        LD BC,16
        CALL GET0
        LD HL,V_OWNER+1
        LD A,(HL)
        SUB 022H
        LD (HL),A
        JP READPD
'''
    if rc and mode=='checkpoint':
        for marker in ('V_READY:', 'VR_PAD:', 'VR_OK:', 'V_COMMAND:'):
            assert var.count(marker)==1
            var=var.replace(marker,marker+' CALL POLLIRQ\n')
        var=var.replace('VE_NEXT:', 'VE_NEXT: LD A,B\n        AND 31\n        CALL Z,POLLIRQ')
    refs = {**symbols, **g, **pd, **kg}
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
    direct=dict(CCP_EDUP=0x4920,CCP_EDDOWN=0x4923,CCP_EDCLEAR=0x4926,CCP_EDFIN=0x3703)
    for key in paths:
        if key in direct:
            exits+=f'{key}: JP {direct[key]}\n'
            continue
        exits += f'{key}: LD HL,{symbols[key]}\n        JP LEAVEKEY\n'
    edit = branch(section('CCP_EDGRAPH','CCP_EDUP'))
    helpers = """        LD A,E
        OR A
        JP NZ,0492CH
        PUSH DE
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
    helpers += """        OR A
        JP Z,03706H
"""
    endkey=endkey.replace('        JP KEYOUT','        JP 03709H')
    keyrefs = dict(refs, CCP_HTMP=0x35a0, CCP_HSKIP=0x35a1, QUICK=0x35a2)
    ops, ol = asm('editing',0x3300,edit+exits+endkey,keyrefs)
    put(segment,0x3300,ops,0x3593)
    keys,_ = asm('keys',0x3600,helpers+decode,dict(keyrefs,**ol))
    put(segment,0x3600,keys,0x381d)
    # Display operations run while the outer dispatcher is waiting for input.
    # Counted text remains a single Bank 0 call per span.
    draw=section('CCP_EDDRAW','CCP_SEPARATE').replace('JP      CCP_EDGET','JP      POLL')
    finish=section('CCP_EDFIN','MP07').replace('RET     Z','JP      Z,BLANK').replace(
        'CALL    CCP_HADD','CALL    04929H')
    paint=f"""        JP CCP_EDDRAW
        JP CCP_EDFIN
        JP FIRST
        JP RETURNKEY
FIRST:  XOR A
        LD (CCP_EDOLD),A
        JP CCP_EDDRAW
RETURNKEY:
        LD DE,023A9H
        OR A
        SBC HL,DE
        ADD HL,DE
        JP NZ,KEYOUT
""" + draw + finish + f"""
        LD HL,0255DH
        JP KEYOUT
BLANK:  LD HL,{symbols['CCP_HXBAD']+1}
        JP KEYOUT
POLL:   LD HL,020CEH
        JP KEYOUT
BDOS:   LD IX,5
        JP PAINTCALL
CCP_INPUTPROMPT:
        LD IX,{symbols['CCP_INPUTPROMPT']}
        JP PAINTCALL
CCP_EDTEXT:
        LD IX,{symbols['CCP_EDTEXT']}
        JP PAINTCALL"""
    display,_=asm('display',0x3700,paint,dict(keyrefs,CCP_EDOLD=0x35a3))
    put(segment,0x3700,display,0x381d)
    assert len(keys)<=0x100
    # Use the bound history pointer, not a hardcoded default directory layout.
    nav=section('CCP_EDUP','CCP_EDDRAW').replace('JP      Z,CCP_EDGET','JP      Z,HWAIT')
    nav=nav.replace('JR      CCP_EDDRAW','JP      HSEND')
    hist=section('CCP_HINIT','CCP_NAVIGATE').replace('LD      DE,HISTCAP+1','LD      DE,(038F8H)')
    setup="""        JP HUP
        JP HDOWN
        JP HCLEAR
        JP HSTORE
        CALL HFETCH
        CALL CCP_HINIT
        CALL HWRITE
        LD HL,026C0H
        JP KEYOUT
HUP:    CALL HFETCH
        JP CCP_EDUP
HDOWN:  CALL HFETCH
        JP CCP_EDDOWN
HCLEAR: CALL HFETCH
        JP CCP_HCLEAR
HSTORE: CALL HFETCH
        CALL CCP_HADD
        JP HWRITE
HFETCH: LD HL,038F8H
        LD BC,4
        CALL GET0
        LD HL,(038F8H)
        LD BC,9
        ADD HL,BC
        JR C,HOFF
        LD (HLEN),HL
        LD A,H
        OR L
        JR Z,HOFF
        LD BC,385
        OR A
        SBC HL,BC
        JP NC,HOFF
        LD HL,(038FAH)
        LD DE,06EF4H
        OR A
        SBC HL,DE
        JP C,HOFF
        ADD HL,DE
        LD BC,(HLEN)
        ADD HL,BC
        JR C,HOFF
        LD DE,072F4H
        OR A
        SBC HL,DE
        JP NC,UPPER
        JR HVALID
UPPER:  JP NZ,HOFF
HVALID: CALL HPTR
        CALL READPDBYTE
        CALL HPTR
        LD DE,HISTBASE
        LDIR
        RET
HOFF:   XOR A
        LD (HLEN),A
        LD (HLEN+1),A
        LD (CCP_HPOS),A
        RET
HPTR:   LD HL,(038FAH)
        LD A,H
        SUB 022H
        LD H,A
        LD BC,(HLEN)
        RET
HWRITE: LD HL,(HLEN)
        LD A,H
        OR L
        RET Z
        CALL HPTR
        EX DE,HL
        LD HL,HISTBASE
        LDIR
        CALL HPTR
        JP WRITEPDBYTE
HWAIT:  JP CCP_EDGET
""" + nav + """
HSEND:  CALL HWRITE
        JP CCP_EDDRAW
""" + hist
    if narrow:
        # HINIT touches only the magic, version, record count and used length.
        setup=setup.replace('        CALL HFETCH\n        CALL CCP_HINIT',
                            '        CALL HHEADER\n        CALL CCP_HINIT',1)
        setup=setup.replace('HFETCH: LD HL,038F8H',"""HHEADER:
        CALL HDESC
        LD HL,(HLEN)
        LD A,H
        OR L
        RET Z
        LD HL,6
        LD (HLEN),HL
        JR HCOPY
HFETCH: CALL HDESC
        LD HL,(HLEN)
        LD A,H
        OR L
        RET Z
HCOPY:  CALL HPTR
        CALL READPDBYTE
        CALL HPTR
        LD DE,HISTBASE
        LDIR
        RET
HDESC:  LD HL,038F8H""")
        setup=setup[:setup.index('HVALID:')]+'HVALID: RET\n'+setup[setup.index('HOFF:'):]
    href=dict(keyrefs,**ol)
    href.update(LY_PD2=0x35ac,HLEN=0x35b0,HISTBASE=0x3b40,HISTDATA=0x3b4a,
                CCP_HPOS=0x3b46,CCP_HTMP=0x3b47,CCP_HSKIP=0x3b48)
    history,_=asm('history',0x4920,setup,href)
    put(segment,0x4920,history,0x4b40)
    print('history',len(history),'display',len(display))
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
    put(segment,0x4600,mon,0x4920)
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
    put(segment,0x3b00,classifier,0x3b40)
    monrefs.update(cl)
    if direct_state:
        stacks,_=asm('stacks',0x4d00,Path(__file__).with_name('stacks.inc').read_text(),{**refs,**vl})
        put(segment,0x4d00,stacks,0x4eb0)
        loop=loop.replace(call(0x1eb0),call(0x288d))
        loop=loop.replace('EXT:\n', 'EXT:\n        CALL 04D00H\n        JP C,TOP\n        '+call(0x288a)+'\n        JP C,TOP\n')
    if fast:
        loop=loop.replace('CALL IMPORT\n        CALL V_EXPAND','CALL EXPIN\n        CALL V_EXPAND')
        loop=loop.replace('REJECT: CALL EXPORT','REJECT: CALL WRITEPD')
    if mode=='checkpoint' and rc:
        loop=loop.replace('TOP:', 'TOP: CALL POLLIRQ').replace('DISPATCH:\n','DISPATCH:\n        CALL POLLIRQ\n').replace('        CALL V_EXPAND','        CALL V_EXPAND\n        CALL POLLIRQ').replace('        CALL V_COMMAND','        CALL V_COMMAND\n        CALL POLLIRQ')
    body, labels = asm('loop', 0x3200, loop, dict(monrefs, **ml))
    put(segment, 0x3200, body, 0x3300)
    for start, dest in [(0x1e85,'TOP'), (0x1e9e,'DISPATCH'), (0x1ea8,'FINAL')]:
        put(slot, start, asm('jump', start, f"        LD HL,{labels[dest]}\n        JP ENTER2",g)[0], start+6)
    put(slot, 0x1eb0, old[0x88:0x9e]+b'\xc9', 0x1ed0)
    put(slot, 0x1ed0, bytes.fromhex('3af73cb7c9'), 0x1ee1)
    cold = f"""        LD SP,070B0H
RETRY:  LD HL,FILE+12
        LD B,24
        XOR A
RESET:  LD (HL),A
        INC HL
        DJNZ RESET
        LD A,'O'
        LD (MSG),A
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
        LD A,(FILE+9)
        CP 'B'
        JR Z,ASK
        LD HL,BAK
        JR CHANGE
ASK:    LD DE,REPAIR
        LD C,9
        CALL 5
        LD C,1
        CALL 5
        LD HL,SYS
CHANGE: LD DE,FILE+9
        LD BC,3
        LDIR
        JP RETRY
BAK:    DB 'BAK'
SYS:    DB 'SYS'
REPAIR: DB 13,10,'Restore {name} on A0 and press a key to retry.',13,10,'$'
MSG:    DB 'O B2 segment failed',13,10,'$'
DEST:   DW 0
FILE:   DB 1,'{name[:4]}    SYS'
        DW 0,0,0,0,0,0,0,0,0,0,0,0"""
    boot, _ = asm('cold', 0x3df6, cold, symbols)
    put(slot, 0x3df6, boot, 0x3fbd)
    put(slot, 0x1e00, bytes.fromhex('c3f63d'), 0x1e03)
    print(name, 'loop', len(body), 'variables', len(v), 'paired', len(code)+len(data), flush=True)
    return package(bytes(slot)), bytes(segment)
