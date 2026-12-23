"""Bind the isolated BASIC image after include expansion and before assembly."""
import re


def splice(src, start, end, body):
    lo = src.index(start)
    return src[:lo] + body + '\n' + src[src.index(end, lo):]


def wide_bdos(src):
    """USB profiles publish CKS=0. Use those bytes for wide directory and ALV access."""
    src = splice(src,'UB_CSUM:', 'UB_IOREAD:', '''; Private loader operations. Preserve the directory cursor, FCB and link.
XAL:    PUSH IX
        PUSH IY
        CALL 0FDCAH
        POP IY
        POP IX
        LD A,C
        OR A
        RET
XVIEW:  CALL XBIG
        LD B,18
        JP Z,XAL
        LD HL,(UB_ALVP)
        RET
XBIG:   LD A,(UB_DSM+1)
        CP 127
        RET
XPOS:   LD A,(UB_RREM)
        CALL 09A0H
        JP XTRACK''')
    src = splice(src,'        XOR     A\n        CALL    UB_CSUM','        LD      A,1','')
    src = splice(src,'        LD      A,1\n        CALL    UB_CSUM','        XOR     A','')
    src = splice(src,'UB_DIRLOAD:', '        LD      A,(UBS_COK)', '''UB_DIRLOAD:
        LD B,H
        LD C,L
        CALL UB_DIRCOUNT
        OR A
        SBC HL,BC
        JR C,UB_DIRBAD
        JR Z,UB_DIRBAD''')
    src = src.replace('LD      B,L\n        RET\n\n  ; Position BIOS','RET\n\n  ; Position BIOS')
    src = src.replace('LD      A,(UBS_CREC)\n        CP      C','LD      HL,(UBS_CREC)\n        OR A\n        SBC HL,BC')
    src = src.replace('LD      A,C\n        LD      (UBS_CREC),A','LD      (UBS_CREC),BC')
    src = src.replace('LD      A,(UBS_CREC)\n        LD      C,A\n','')
    src = src.replace('UBS_CREC:       DB','UBS_CREC:       DW')
    src = splice(src,'UB_DIRPOS:', 'UB_POSITION:', 'UB_DIRPOS: LD HL,(UBS_CREC)')
    src = src.replace('        PUSH    HL\n        LD      HL,(UB_DPBC+13)','XTRACK: PUSH    HL\n        LD      HL,(UB_DPBC+13)')
    src = src.replace('ADD     HL,DE\n        LD      A,(UB_DPBC+2)\n\nUB_RMSH','ADD     HL,DE\n        CALL XBIG\n        JP Z,XPOS\n        LD      A,(UB_DPBC+2)\n\nUB_RMSH')
    # Context changes can reuse a complete vector. Erasing extents
    # always requires a fresh ownership scan, even on the same drive.
    login = '        CALL    UB_ALLOGIN'
    for caller, helper in [('        PUSH    BC', 'XLOGIN'),
                           ('        JP      NZ,UB_BAD', 'XFORCE')]:
        site = caller + '\n' + login
        if src.count(site) != 1:
            raise ValueError('missing allocation rebuild call for ' + helper)
        src = src.replace(site, caller + '\n        CALL XBASE+' + helper + '-PINWRAP')
    src = splice(src,'        LD      (UB_ALVP),DE','        LD      HL,UB_DPBC+9','''        LD (UB_ALVP),DE
        CALL XBIG
        JR NZ,XSMALL
        LD DE,(UB_DPBC+9)
        CALL XBASE+XREUSE-PINWRAP
        RET Z
        NOP                 ; preserve the fixed COM_ERR address
        JR XSCAN
XSMALL: JP XBASE+XSHORT-PINWRAP
UB_ALCLR: LD (HL),A
        INC HL
        DJNZ UB_ALCLR''')
    src = src.replace('        LD      (DE),A\n        LD      A,2\n        LD      (UB_ITMODE),A','        LD      (DE),A\nXSCAN:  LD      A,2\n        LD      (UB_ITMODE),A')
    src = src.replace('        CALL    UB_ALADDR','''        CALL XBIG
        JR NZ,XNORMAL
        LD B,16
        CALL XAL
        JR UB_ALRET
XNORMAL:CALL    UB_ALADDR''')
    src = src.replace('UB_ALFREE: ','''UB_ALFREE:
        CALL XBIG
        LD B,17
        JP Z,XAL
        ; ''')
    # A pointer to the short public vector would silently report stale data.
    src = src.replace('        LD      HL,(UB_ALVP)           ; UB_CONTEXT', '''        CALL XVIEW                     ; UB_CONTEXT''')
    return src


def bind(name, src):
    from pathlib import Path
    if name == 'bdos' and (Path(__file__).resolve().parents[1]/'usb-profile').exists():
        src = wide_bdos(src)
        # 7AFC..7AFF are reserved at the end of the HBIOS reader. The
        # simulator supplies the same hardware mask at FF90..FF93.
        linear = (Path(__file__).resolve().parents[1]/'linear-profile').exists()
        flags = '0FF90H' if linear else '07AFCH'
        scratch = '0FF92H' if linear else '07AFEH'
        # Leave Function 28 and selective resets on the soft vector.
        src = splice(src,'UB_ROVEC:', 'UB_GETDPB:', """UB_ROVEC:
        CALL XBASE+XFLAGS-PINWRAP
        JP UB_RETHL""")
        src = splice(src,'UB_CHECKRO:', '        CALL    UB_TESTBIT', """UB_CHECKRO:
        CALL XBASE+XFLAGP-PINWRAP""")
        src = src.replace('PINLAST:', f"""XFLAGP: CALL XBASE+XFLAGS-PINWRAP
        LD ({scratch}),HL
        LD HL,{scratch}
        RET
XFLAGS: PUSH DE
        LD DE,({flags})
        LD HL,(UB_RDONLY)
        LD A,H
        OR D
        LD H,A
        LD A,L
        OR E
        LD L,A
        POP DE
        RET
PINLAST:""")
    read = 'CALL 0FDF5H'
    if name in ("bdos","recovery-boot","system","recovery"):
        src=src.replace("        LD A,0AAH\n        OUT (160),A\n        LD A,080H\n        OUT (160),A","        DI")
    if name == 'console':
        src = src.replace('cpmsim commands', 'cpmsim linear' if (Path(__file__).resolve().parents[1]/'linear-profile').exists() else 'HBIOS study').replace('A0:EXIT halts cpmsim.', 'Boot drive: A:')
    if name == 'gates':
        src = src.replace('ALVIEW: DS 128', 'ALVIEW: DS 256')
        src = src.replace('IN A,(MMU)', read).replace('OUT (MMU),A', '''PUSH AF
        CALL 0FDFBH
        POP AF''')
    if name == 'bridge':
        src = src.replace('OUT (21),A', '''LD SP,0FDF0H
        CALL 0FDFBH''')
    if name == 'system':
        src = splice(src, '        OUT (23),A', '        LD HL,03000H', '''        CALL WARMKIT
        CALL 0FDF5H
        OR A
        JP NZ,FAIL''')
    if name in ('manager', 'recovery-return'):
        src = src.replace('IN A,(21)', read)
    if name == 'memquery':
        src = src.replace('IN A,(22)', 'LD A,128')
    if name in ('reader','recovery-boot'):
        src = splice(src,'READ:   LD A,D','        OR A\n        RET NZ', 'READ:   CALL 07809H')
    if name == 'recovery':
        src = src.replace('MAPOK:', 'MAPOK:  LD HL,ROUTES\n        CALL 0781FH')
        # No RTC or periodic timer is required. The launcher can request
        # the menu on fast emulators where the poll window is very short.
        src = splice(src, '; cpmsim seconds', 'WAITKEY:', """        LD A,(07814H)
        CP 'R'
        JR NZ,NORMAL
        XOR A
        LD (07814H),A
        JR ENTER
NORMAL: LD DE,180""")
        src = splice(src, 'TICK:   IN A,(26)', 'LIMIT:', 'TICK:')
        src = splice(src, '        LD HL,UNIT', '        LD A,(ACTION)', """        LD A,(ACTION)
        OR A
        JR Z,QUIET
        LD HL,UNIT
        CALL SAY
        LD A,(0780FH)
        RRCA
        RRCA
        RRCA
        RRCA
        CALL DIGIT
        LD A,(0780FH)
        CALL DIGIT
        LD HL,NEWLINE
        CALL SAY
QUIET:""")
        src = splice(src, 'UNIT:   DB', 'ENABLED:', """UNIT:   DB 'A: HBIOS unit 0x',0
NEWLINE: DB 13,10,0""")
        src = src.replace('BetterCP/M recovery', 'BetterCP/M Banked recovery')
    if name == 'bios':
        # Even IBM 3740's 128-byte records arrive via 512-byte HBIOS I/O.
        src = splice(src, 'ZR_SIZE:', 'ZR_SLOT:', 'ZR_SIZE: LD A,2\n        RET')
    if name == 'saved-map':
        from pathlib import Path
        caps = Path(__file__).resolve().parents[1]/'src/banked/romwbw/capabilities.inc'
        src = src[:src.index('SAVEMAP:')] + caps.read_text()
    if name == 'drive-query':
        # Configuration saves are unavailable on this profile.
        src = src.replace('CP 053H\n        JP Z,SAVEMAP', 'CP 049H\n        JP Z,07824H')
        src = splice(src, '        LD HL,2                    ; setters', 'INVALID:',
                     '        JP SAVEMAP')
        src = splice(src, '        OR A\n        JR NZ,BOUND', 'BOUND:',
                     '        CALL SAVEMAP+3')
    if name == 'mapper':
        # Classic RomWBW hd512. Keep the published mapper entry addresses.
        src = splice(src,'Z_MAP:', '        POP IX\n        XOR A', '''Z_MAP:
        PUSH IX
        LD A,(BIO_DRIVE)
        CP 16
        JP NC,Z_BADIX
        CALL Z_DPH
        LD DE,17
        ADD HL,DE
        LD A,(HL)               ; SPT identifies the installed format
        CP 26
        JP Z,IBM
        CP 40
        JR Z,MM
        CP 64
        JP NZ,Z_BADIX
        LD HL,(BIO_TRACK)
        LD DE,1040
        OR A
        SBC HL,DE
        JP NC,Z_BADIX
        ADD HL,DE
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD B,64
        JR SECTOR
; MMI008 data image follows the reserved hd512 system area.
MM:     LD HL,(BIO_TRACK)
        LD DE,160
        OR A
        SBC HL,DE
        JP NC,Z_BADIX
        ADD HL,DE
        ADD HL,HL
        LD D,H
        LD E,L
        ADD HL,HL
        ADD HL,HL
        ADD HL,DE
        INC H
        LD B,40
SECTOR: LD DE,(BIO_SECTOR)
        LD A,D
        OR A
        JP NZ,Z_BADIX
        LD A,E
        CP B
        JP NC,Z_BADIX
        AND 3
        LD (BIO_QUART),A
        SRL E
        SRL E
        LD A,B
        CP 40
        JR NZ,LINEAR
        ; Resolve logical slot through the FDF's 1-based physical IDs.
        PUSH HL
        LD A,(BIO_DRIVE)
        CALL Z_DPH
        LD DE,36
        ADD HL,DE
        LD DE,(BIO_SECTOR)
        SRL E
        SRL E
        ADD HL,DE
        LD E,(HL)
        DEC E
        POP HL
LINEAR: ADD HL,DE
        JR STORE
; IBM 3740 uses 26 skewed 128-byte records per track. Translate the
; record before choosing the quarter of a 512-byte HBIOS sector.
IBM:    LD DE,(BIO_SECTOR)
        LD A,D
        OR A
        JP NZ,Z_BADIX
        LD A,E
        CP 26
        JP NC,Z_BADIX
        ADD HL,DE               ; HL pointed to SPT
        LD DE,19
        ADD HL,DE
        LD C,(HL)
        DEC C
        LD B,0
        LD HL,(BIO_TRACK)
        LD A,H
        OR A
        JP NZ,Z_BADIX
        LD A,L
        CP 77
        JP NC,Z_BADIX
        ADD HL,HL
        LD D,H
        LD E,L
        ADD HL,HL
        ADD HL,DE
        ADD HL,HL
        ADD HL,HL
        ADD HL,DE
        ADD HL,BC
        LD A,L
        AND 3
        LD (BIO_QUART),A
        SRL H
        RR L
        SRL H
        RR L
        INC H
STORE:  LD (ZP_OFFSET),HL
        LD A,2
        LD (ZP_SIZE),A
        JP HBOK
        DS 09D6H-$
HBOK:''')
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        if (root/'usb-profile').exists():
            src = splice(src,'Z_MAP:', '        POP IX\n        XOR A',
                         (root/'src/banked/romwbw/volume-map.inc').read_text())
        src = splice(src,'Z_TRANSFER:', 'Z_BOOTREAD:', '''Z_TRANSFER:
        PUSH AF
        LD A,(BIO_DRIVE)
        LD (07822H),A
        POP AF
        LD DE,(ZP_OFFSET)
        JP 0780CH
        DS 0A60H-$''')
        src = splice(src,'Z_BOOTIO:', 'Z_API:', '''Z_BOOTIO:
        OR A
        JR NZ,HBNO
        LD A,C
        OR A
        JR NZ,HBNO
        CALL 07809H
        PUSH AF
        LD DE,128
        ADD HL,DE
        POP AF
        RET
HBNO:   LD A,1
        OR A
        RET
        DS 0AD1H-$''')
    src = src.replace('IN A,(0)', 'CALL 07806H').replace('IN A,(1)', 'CALL 07803H')
    src = src.replace('OUT (1),A', 'CALL 07800H').replace('OUT (5),A','NOP\n        NOP')
    src = re.sub(r'OUT +\((10|17|25|160)\),A', 'NOP\n        NOP', src)
    src = re.sub(r'IN +A,\(2[56]\)', 'LD A,0',src)
    return src


def utilities(builder, root, formats):
    """Bind the distribution CONFIG parser and menu to the HBIOS capabilities."""
    from build_banked_floppies import alias_config, change
    from build_banked import directives
    from banked_disk_ui import dup
    from banked_cli import frontend
    b = root/'src/banked'
    alias_config(b)
    menu = b/'config-show.mac'
    cli = b/'config-alias.inc'
    usb = (root/'usb-profile').exists()
    if usb:
        from build_banked_floppies import volume_workbench
        size = volume_workbench(root, change)
        change(menu,'FDSIZE EQU 21376',f'FDSIZE EQU {size}')
        import build_rcp_transients as rcp
        code, syms = builder.assemble('usb-dir', rcp.ORIGIN, rcp.dir_source(banked=True))
        (root/'dir.com').write_bytes(rcp.transient(code,syms['BC_DIR'],syms['UV_CHECK'],syms['UV_TDIR']))
        from build_banked_floppies import assignment_ui
        # Both volume profiles share one physical-device editor.
        change(menu,'SHOW:   CALL IDENTIFY','SHOW:   JP VSHOW')
        change(menu,'CONFIG /SAVE C=3 D=2 P=-  or  C=MMI008@3 D=MMF055@2',
               'CONFIG /BIND E 3 MMF046 or CONFIG /SAVE')
        change(menu,'CONFIG /LOGICAL=B /PHYSICAL=1 /FORMAT=MMF045 or CONFIG /FORMATS',
               'CONFIG /DEVICES or CONFIG /FORMATS or CONFIG /SWAP A B')
        change(menu,'/LOGICAL=A /PHYSICAL=1 /FORMAT=MMF045   Bind now (A-P, 0-15).',
               '/BIND E 3 MMF046   or /SET M RAM or /SET E OFF')
        change(menu,'/SAVE assignments', '/SAVE            ')
        # Replace the cpmsim slot editor, retaining the startup DIRTY branch.
        menu.write_text(splice(menu.read_text(), '        LD HL,SMSG', 'MAPLIST: JP MAPSAVE',
                               """        LD HL,SMSG
        CALL PUTS
        CALL CONFIRM
        JP VSAVE""").replace('MAPLIST: JP MAPSAVE', ''))
        change(menu, '        LD DE,STOK', '        XOR A\n        LD (DIRTY),A\n        LD DE,STOK')
        change(menu,'Enter * for current map or slots C=14 O=2. Empty cancels.',
               'Save devices and drive assignments. Images start empty.')
        cli.write_text((b/'romwbw/volume-config.inc').read_text().replace(
            '; @device-list@', (root/'src/utilities/disk/device-list.inc').read_text()).replace(
            '; @device-editor@', (b/'volume-editor.inc').read_text()).replace(
            '; @assignment-ui@', assignment_ui(b,usb=True)))
        if not (root/'linear-profile').exists():
            from native_commands import configure
            configure(root, b, cli, change)
        if (root/'linear-profile').exists():
            # Keep the legacy USB0 and USBHD spellings specific to RomWBW.
            source = splice(cli.read_text(), '        JR Z,VHARD', 'VHARD:', '        JR NZ,VFOPT2')
            source = splice(source, '        JR Z,VFLOP', 'VFLOP:', '        JR NZ,VIDE')
            source = splice(source, 'VHDOPT: DB', 'VIDEOPT:', '')
            cli.write_text(splice(source, '; @host-prefix@', '; @end-host-prefix@',
                                  'PUSH HL\n        LD HL,VIMAGE\n        CALL PUTS\n        POP HL')
                           .replace('MD0   ','MMU   ').replace('IDE0','BOOT').replace('slices 0-15','system disk')
                           .replace('[N] BOOT slice  ',''))
        change(menu, "        CP 'D'\n        JP Z,LOGMENU", "")
        change(menu, "[ C ] Physical media devices", "[ C ] Disk drive configuration")
        change(menu, "        DB '[ D ] Disk formats',13,10", "")
        change(menu, "A-D, F", "A-C, F")
        menu.write_text(splice(menu.read_text(), 'LOGMENU:', 'EDITDRIVE:',
                               'LOGMENU: JP PHYSMENU'))
        change(menu, '        JP Z,CFBACK\n        CP 13\n        JR Z,VDEND',
               '        JP Z,EDCANCEL\n        CP 13\n        JR Z,VDEND')
        if (root/'linear-profile').exists():
            change(cli, "        CP 'N'\n        JP NZ,LDEDIT", "        JP LDEDIT")
    else:
        (b/'alias-ids.inc').write_text("        DB 'Native RomWBW slices support HD512 only.',13,10,'$'\n")
        change(cli,'; @assignment-ui@',(b/'romwbw/assign-fixed.inc').read_text())
        # HD512 is five characters in a six-byte ID field.
        change(cli, 'GETID:  CALL NEXTARG', '''GETID:  LD A,C
            CP 1
            JR NZ,REGULAR
            LD A,B
            OR A
            JR Z,PADID
            LD A,(HL)
            CP '"'
            JR Z,PADID
            CP ' '
            JR NZ,REGULAR
PADID:  LD A,' '
            JR STOREID
REGULAR: CALL NEXTARG
STOREID:''')
        change(cli, '        LD BC,043B5H', '        CALL VERIFYFMT\n        LD DE,REQ\n        LD BC,043B5H')
        cli.write_text(cli.read_text().split('BINDERROR:')[0]+(b/'romwbw/config.inc').read_text())
        change(menu, 'CALL DETECT', 'CALL HBNAME')
        change(menu, 'LD A,(REQ+1)\n        CALL DECIMAL', 'LD A,(REQ+76)\n        CALL DECIMAL')
        change(menu, "TRACK:  DB '  first track $'", "TRACK:  DB '  slice $'")
        change(menu, 'LD A,(REQ+65)\n        CALL DECIMAL', 'LD A,(REQ+77)\n        CALL DECIMAL')
        change(menu, 'Same unit means shared media.', 'HBIOS units and slices.')
        change(menu, 'A /PHYSICAL=1 /FORMAT=MMF045   Bind now (A-P, 0-15).', 'A /PHYSICAL=2 /FORMAT=HD512   Check current binding.')
        change(menu, 'B /PHYSICAL=1 /FORMAT=MMF045', 'A /PHYSICAL=2 /FORMAT=HD512')
        change(menu, 'List available floppy format IDs.', 'List native formats.')
        change(menu, 'Save a drive map for next cold boot.', 'Unavailable under HBIOS.')
    change(b/'config-save.inc', '        JP MEDIA', '        JP SHOW')
    # Never interpret a cpmsim selector list as a RomWBW drive map.
    target = 'VSAVETAIL' if usb else 'UNSUPPORTED'
    change(b/'config-save.inc', 'MAPSAVE: LD (TAILPTR),HL',
           f'MAPSAVE: JP {target}\n        LD (TAILPTR),HL')
    inc = {key: directives(formats[0].binding(0)[1:]) for key in
           ('profile-binding.inc', 'mmi-binding.inc', 'mmf-binding.inc')}
    (root/'config.com').write_bytes(builder.assemble('config-show', 256, includes=inc)[0])
    # DUP expects floppy tracks. It cannot safely operate on hd512 or a
    # read-only archive. Keep its floppy operations for the MMI008 image.
    change(b/'dup.mac', '        LD HL,ONE+2', '''        LD A,(ONE+75)
        CP 3
        JP NZ,BAD
        LD A,(TWO+75)
        CP 3
        JP NZ,BAD
        LD HL,ONE+2''')
    change(b/'dup.mac', 'Check drive, format, A/B protection and source.', 'DUP needs a writable floppy image.')
    if usb:
        from banked_cli import SCREENS_BANKED
        title, usage, rows = SCREENS_BANKED['DUP']
        host = (root/'linear-profile').exists()
        options = [rows[0], ('/VERIFY d:', 'Read every sector. /CHECK is equivalent.'),
                   rows[2], ('/FORMAT d:', 'Erase only the directory. Y confirms.'),
                   ('/FORMAT d: /FULL', 'Erase and read back every sector.')]
        if not host:
            options.insert(1, ('/CREATE d: path', 'Default .DSK. Also .IMG or .RAW. Optional /FULL.'))
        SCREENS_BANKED['DUP'] = title, usage, options
    text = frontend(root, 'DUP', dup())
    if usb:
        # Only the FAT profile appends the USB image creator.
        if not host:
            text = text.replace('        CALL DCPARSE', """        LD A,(80H)
        CP 4
        JR C,OLDPARSE
        LD HL,(082H)
        LD DE,0432FH
        OR A
        SBC HL,DE
        JR NZ,OLDPARSE
        LD A,(084H)
        CP 'R'
        JR NZ,OLDPARSE
        JP NEWIMAGE+3
OLDPARSE: CALL DCPARSE""")
        text = text.replace('        LD DE,DCCHECK', """        LD DE,DCVERIFY
        LD B,6
        CALL DCMATCH
        LD A,3
        JR NC,DCOP
        LD DE,DCCHECK""").replace("DCCHECK: DB", "DCVERIFY: DB 'VERIFY'\nDCCHECK: DB")
        text = text.replace('/FORMAT A: | /COPY A: B: | /CHECK A:', '/FORMAT D: [/FULL] | /COPY D: E: | /VERIFY D:')
        text = text.replace('Check a disk for errors', 'Verify all sectors')
        text = text.replace('DCEND:\n        CALL DCSKIP', """DCEND:  CALL DCSKIP
        JR C,DCFINISH
        LD A,(DCMODE)
        CP 1
        JP NZ,DCFAIL
        LD A,C
        CP 5
        JP NZ,DCFAIL
        LD DE,DFOPT
        LD B,5
DFMATCH:LD A,(DE)
        CP (HL)
        JP NZ,DCFAIL
        INC DE
        INC HL
        DJNZ DFMATCH
        LD A,1
        LD (DFULL),A
        SCF
DCFINISH:""")
        text = text.replace('BEGIN:  XOR A', """BEGIN:  LD A,(MODE)
        CP 3
        JR Z,DOTHER
        LD C,2
        CP 1
        JR Z,DRUN
        LD A,(DFULL)
        LD C,A
        LD A,(DCMODE)
        OR A
        JR NZ,DRUN
        LD HL,DMETHOD
        CALL PUTS
        CALL CHOICE
        LD C,0
        CP 'Q'
        JR Z,DRUN
        CP 'F'
        JP NZ,DMAIN
        INC C
DRUN:   LD A,(DST)
        CALL NEWIMAGE
        JP RESULT
DMETHOD:DB 13,10,'[Q] Quick directory erase  [F] Full erase  ^C Return',13,10,0
DFOPT:  DB '/FULL'
DFULL:  DB 0
DOTHER: XOR A""")
        text = text[:text.rindex('        END')] + 'NEWIMAGE: END\n'
    program = builder.assemble('hbdup', 256, source=text)[0]
    if usb:
        directory = (b/'dup-directory.inc').read_text()
        parts = [('hbvolume', b/'dup-volume.mac')]
        if not host:
            parts.append(('hbcreate', root/'tools/fat-create.mac'))
        for part, path in parts:
            origin = 256 + len(program)
            source = path.read_text().replace('; @directory@', directory)
            program += builder.assemble(part,origin,
                source=f'USB EQU 1\n        ASEG\n        ORG {origin}\n'+source)[0]
        if len(program) + 256 >= 0x3800:
            raise ValueError('DUP overlaps transient stack')
    (root/'dup.com').write_bytes(program)
