"""Boot the real Banked 1.0.3 core on emu_avw and optionally EmulatorKit RC2014. Engineering only."""
import argparse
import json
import os
import shutil
import subprocess
import struct
import sys
import time
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from build_banked_floppies import stage, change
from check_banked_calls import assemble, check
from fdf_format import FDFFormat, select_fdf
from build_fdf_catalog import volume_fdb
from romwbw_media import DIRECTORY, DISKDEFS, SIZE, image
from test_romwbw_system import Terminal

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'tools/fixtures/hbios103'
PROMPT = r'\rA0 \[ROOT\]>  \rA0 \[ROOT\]> '


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def link(work, kit, *, usb=False, linear=False):
    # Keep the release generator, placement checks, boot CRCs and map IDs.
    tree = work/'tree'
    stage(tree)
    if linear:
        (tree/'linear-profile').touch()
    if usb:
        rom = tree/'src/banked/romwbw'
        change(rom.parent/'config-show.mac', '        LD DE,TRACK',
               '        LD A,(REQ+75)\n        CP 5\n        JR Z,NEWLINE\n        LD DE,TRACK')
        shutil.copyfile(rom/'volume-caps.inc',rom/'capabilities.inc')
        (tree/'usb-profile').touch()
        import banked_cpx
        banked_cpx.stage(tree)
        # A 4096-byte allocation vector cannot be borrowed across banks.
        # The USB BDOS returns HL=0 and DE=free blocks in this case.
        change(tree/'src/utilities/dir-free.inc','        EX DE,HL', '''        LD A,H
        OR L
        JR NZ,DX_VECTOR
        POP HL
        LD (DF_VALUE),DE
        LD HL,0
        LD (DF_VALUE+2),HL
        LD A,4
        LD (DF_SHIFT),A
        CALL DF_SCALE
        JR DX_PRINT
DX_VECTOR:
        EX DE,HL''')
        change(tree/'src/utilities/dir-free.inc','        LD HL,DF_VALUE','DX_PRINT: LD HL,DF_VALUE')
        # STAT also calls Function 27. Keep its existing bitmap path for
        # smaller drives and use its 24-bit decimal printer for both.
        stats = tree/'src/utilities/stat.mac'
        st = stats.read_text().replace('        LD      HL,(FREEKB)\n        CALL    PWORD','        CALL    PRINTFREE')
        st = st.replace('        LD      HL,(FREEKB)\n        LD      DE,MKREMAIN\n        CALL    PLINE',
                        '        CALL    CRLF\n        CALL    PRINTFREE\n        LD      DE,MKREMAIN\n        CALL    PRINT')
        st = st.replace('        LD      (ALV),HL','''        LD      A,H
        OR      L
        JR      NZ,SMALLVEC
        EX      DE,HL
        LD      A,(KSHIFT)
        LD      C,A
        LD      B,0
        CALL    CAPSHIFT
        LD      HL,(SIZEVAL)
        LD      (FREEKB),HL
        LD      A,(SIZEVAL+2)
        LD      (FREEHI),A
        RET
PRINTFREE:
        LD      HL,(FREEKB)
        LD      (SIZEVAL),HL
        LD      A,(FREEHI)
        LD      (SIZEVAL+2),A
        JP      P24
FREEHI: DB      0
SMALLVEC:
        XOR     A
        LD      (FREEHI),A
        LD      (ALV),HL''')
        check(st.count('CALL    PRINTFREE')==4,'STAT free space callers')
        stats.write_text(st)
        # CP/M FCBs can be copied or abandoned. Retain device pins through
        # the lifetime of this transient, even if it explicitly closes an FCB.
        change(rom.parent/'files.mac', '        CALL UB_ENTRY\n; UB_ENTRY returns',
               '        CALL 07B22H\n; UB_ENTRY returns')
        # Assemble the relocated helper with the actual kernel symbols.
        # Only relative branches inside the helper, no private RAM in the TPA.
        change(rom.parent/'bdos.mac','FILEEND:',"""FILEEND:
; This private helper is copied to 7B20h. Keep absolute references
; to its local routines relative to that destination.
XBASE   EQU 07B20H
XOWNER  EQU XBASE+4
XCURRENT EQU XBASE+5
XPREV   EQU XBASE+6
PINWRAP:JR XCLEAR
        JR XPIN
        DB 0FFH,0FFH,0FFH
XCLEAR: LD A,0FFH
        LD (XOWNER),A
        LD (XCURRENT),A
        LD (XPREV),A
        RET
XPIN:   CALL UB_ENTRY
        CP 4
        JR NC,NOPIN
        PUSH AF
        LD A,(FUNC)
        CP 15
        JR Z,PINFCB
        CP 22
        JR NZ,PINEND
PINFCB: LD A,(WINDOW)
        DEC A
        CP 255
        JR NZ,PINUNIT
        LD A,(UB_DRIVE)
PINUNIT:LD C,A
        LD B,13
        PUSH HL
        PUSH IX
        PUSH IY
        CALL 0FDCAH
        POP IY
        POP IX
        POP HL
PINEND: POP AF
NOPIN:  RET
; Erase rebuilds ownership. Tag a vector only after a full scan.
XFORCE: CALL XBASE
XLOGIN: CALL UB_ALLOGIN
        RET NZ
        CALL XBIG
        LD HL,XOWNER
        JR Z,XTAG
        INC HL
XTAG:   LD A,(UB_CTXDRV)
        LD (HL),A
XDONE:  XOR A
        RET
; Z returns directly from UB_ALLOGIN after refreshing the DPH/DPB.
; A disk reset (13/37) clears the relevant login bit.
XREUSE: LD A,(UB_CTXDRV)
        LD C,A
        LD A,(XOWNER)
        CP C
        JR NZ,XMISS
        LD HL,UBS_LOGIN
        CALL UB_TESTBIT
        JR NZ,XDONE
XMISS:  LD A,0FFH
        LD (XOWNER),A
        LD B,15
        CALL XAL
        LD A,1
        OR A
        RET
; CKS=0 on this profile. Bank 0 5500h-55FFh is the unused
; checksum page immediately after the sixteen 80-byte DPHs.
; Keep Function 27 pointing at ALVIEW and exchange bytes, never
; pointers. A miss evicts the older drive. B=0 means 256 bytes.
XSHORT: LD A,(UB_CTXDRV)
        LD C,A
        LD A,(XCURRENT)
        CP C
        JR Z,XTEST
        LD HL,(XCURRENT)
        LD A,H
        LD H,L
        LD L,A
        LD (XCURRENT),HL
        LD HL,(UB_ALVP)
        LD DE,05500H
        LD B,0
XSWAP:  LD A,(DE)
        LD C,(HL)
        LD (HL),A
        LD A,C
        LD (DE),A
        INC HL
        INC DE
        DJNZ XSWAP
        LD A,(UB_CTXDRV)
        LD C,A
        LD A,(XCURRENT)
        CP C
        JR NZ,XNEW
XTEST:  LD HL,UBS_LOGIN
        CALL UB_TESTBIT
        JR NZ,XDONE
XNEW:   LD A,0FFH
        LD (XCURRENT),A
        LD HL,(UB_ALVP)
        XOR A
        LD B,A
        JP UB_ALCLR
PINLAST:""")
        change(tree/'tools/build_banked.py', "        self.place('files',",
               "        (ROOT/'pin.bin').write_bytes(code[ub['PINWRAP']-0x4600:ub['PINLAST']-0x4600])\n"
               "        self.place('files',")
        if not linear:
            # Publish RomWBW RST 08h alongside the CP/M vectors on every launch.
            launch = rom.parent/'launch.mac'
            change(launch,'LD BC,8\n        CALL SEND','LD BC,11\n        CALL SEND')
            change(launch,'VECTORS: JP BIOS+3\n        DB 0,0\n        JP GATE',
                   'VECTORS: JP BIOS+3\n        DB 0,0\n        JP GATE\n        JP 0FFF0H')
        change(rom.parent/'launch.mac','COMTRANSFER:',"""COMTRANSFER:
        CALL 07B20H
        LD BC,0E00H
        PUSH IX
        PUSH IY
        CALL 0FDCAH
        POP IY
        POP IX""")


    change(tree/'src/banked/info-variables.mac',
           'Try HELP, STAT MEM /PAUSE or CONFIG. EXIT halts cpmsim.',
           'Try BIG, STAT MEM /PAUSE or RSX LIST.')
    tools = tree/'tools'
    shutil.copyfile(SRC/'bind.py', tools/'bind.py')
    if usb:
        # DUP and MOUNT share the layout, volume checks and FAT primitives.
        mount = (SRC/'fat-mount.mac').read_text()
        create = (SRC/'fat-create.mac').read_text()
        for part in ('profile', 'volume', 'fat'):
            tag = f'; @{part}@'
            check(create.count(tag) == mount.count(tag) == 1, 'missing shared FAT section')
            start = mount.index(tag) + len(tag)
            end = mount.index(f'; @end-{part}@', start)
            create = create.replace(tag, mount[start:end])
        (tools/'fat-create.mac').write_text(create)
    base = tools/'build_banked.py'
    change(base, 'SAVED_IMAGE = 0x2c00', 'SAVED_IMAGE = 0x2e00')
    change(base, '        path.write_text(expand_layout(source)',
           '        from bind import bind\n        source = bind(name, source)\n'
           '        path.write_text(expand_layout(source)')
    change(base, 'free = 65536 - stack - 32', 'free = 0xfdf5 - stack - 32')
    change(base, 'Memory map (cpmsim)', 'Memory map (HBIOS)')
    # Insert live HBIOS counts between the title and the linked layout.
    change(base, "('BMLOW', header+b'$')",
           "('BMTITLE', header.split(b'\\r\\n', 2)[1]+b'\\r\\n$'), "
           "('BMLOW', header.split(b'\\r\\n', 2)[2]+b'$')")
    stat = tree/'src/banked/stat-log.inc'
    change(stat, '        LD DE,BMLOW',
           '        CALL CRLF\n        LD DE,BMTITLE\n        CALL PRINT\n'
           '        CALL HBBANKS\n        LD DE,BMLOW')
    with stat.open('a') as f:
        f.write('\n'+(ROOT/'src/banked/romwbw/stat-banks.inc').read_text())
    change(base, 'KiB physical RAM', 'KiB mapped RAM')
    change(base, "+ row(stack+32, free, 'Unassigned common RAM')",
           "+ row(stack+32, free, 'Free after startup')\n"
           "             + row(0xfdf5, 11, 'HBIOS bank translation')\n"
           "             + row(0xfe00, 512, 'HBIOS proxy')")
    if usb:
        change(base, 'free = 0xfdf5 - stack - 32', 'free = 0xfdca - stack - 32')
        change(base, "+ row(stack+32, free, 'Free after startup')",
               "+ row(0xfdca, 43, 'Volume gateway and stack')")
    if linear:
        change(base, 'Memory map (HBIOS)', 'Memory map (cpmsim)')
        change(base, 'HBIOS bank translation', 'cpmsim bank translation')
        change(base, 'HBIOS proxy', 'cpmsim I/O and bank adapter')
        stat.write_text(stat.read_text().split('; Called by STAT MEM only')[0]+'\nHBBANKS: RET\n')
    script = tools/'build_banked_floppies.py'
    # The floppy FDF stores cylinders in one byte. Zero marks LBA media.
    # Only the HBIOS mapper consumes this binding. Its track is 16 bits.
    change(script, "saved_media='14=MMF055'", "saved_media='ccs'")
    change(base, 'fmt.dsm >= 1024', 'fmt.dsm >= 2048')
    change(script, '    formats = [geometry(row,v) for v in volumes]', '''
    from dataclasses import replace
    native = fdf_format.select_fdf(ROOT/'metadata/DISK.FDF','HD512')
    # Preserve the legacy installer envelope. Zero cylinders selects the
    # HBIOS block mapper and the DPB comes from the same entry as CONFIG.
    envelope = replace(native, name='ROOT', lba_sectors=None,
                       sector_ids=tuple(range(1, native.physical_sectors+1)))
    formats = [envelope] * 16
    ''')
    change(script, '    stat = builder.recovery_stat(report)', '''    from bind import utilities
    utilities(builder, ROOT, formats)
    (ROOT/'report.json').write_text(json.dumps(report))
    (ROOT/'core').write_bytes(builder.disk[:61440])
    (ROOT/'info.com').write_bytes(builder.assemble('info',0x100,includes={})[0])
    (ROOT/'stat.com').write_bytes(builder.recovery_stat(report))
    return''')
    if usb:
        from banked_version import VERSION, startup_banner
        # Resolve the product banner before the legacy console adapter runs.
        change(tree/'src/banked/session-startup.inc', '1.0.3 cpmsim random I/O', startup_banner(linear))
        change(tree/'src/banked/info-variables.mac', 'Banked 1.0.3 ', f'Banked {VERSION} ')
        change(base, 'Banked 1.0.3 Memory map', f'Banked {VERSION} Memory map')
        # CONFIG and other independent utility versions follow their own releases.
        for path in (tree/'src/banked/config-show.mac', tree/'src/banked/config-menu.inc',
                     tools/'banked_cli.py'):
            path.write_text(path.read_text().replace('1.0.3','1.4'))
    shutil.copyfile(kit/'disks/layout.json', work/'layout.json')
    subprocess.run([sys.executable, '-B', script, '800', kit, work/'800'], check=True, cwd=tree)
    report = json.loads((tree/'report.json').read_text())
    if usb:
        check(report['entry_guard']+32<=0xfdca,'volume gate overlap')
    check(report['common'] == 0xf900 and report['entry_guard']+32 <= 0xfdf0, 'TPA or proxy')
    parts = report['components']
    check(parts['common']['size'] <= 0x500 and parts['os']['size'] <= 0x130, 'staging overlap')
    check('ansi' not in parts and parts['recovery']['size'] <= 0x980, 'private I/O overlap')
    return report


def catalogue(*, bootstrap=False, reference=None):
    """Only two bootstrap rows ship. Other rows are host test or legacy recovery data."""
    from build_banked_floppies import FORMATS, LINEAR_IMAGES
    profiles = [select_fdf(ROOT/'metadata/DISK.FDF','HD512'),
                select_fdf(ROOT/'metadata/volume-bootstrap.fdf','IBM3740')]
    if reference is not None:
        profiles = [select_fdf(ROOT/'metadata/volume-bootstrap.fdf',reference) if reference in ('IBM3740','RAM256','ROM384') else
                    select_fdf(ROOT/'metadata/DISK.FDF',reference)]
    elif not bootstrap:
        profiles.extend(select_fdf(ROOT/'metadata/DISK.FDF',name) for name in (*FORMATS,*LINEAR_IMAGES))
    out = bytearray()
    for f in profiles:
        row = bytearray(128)
        row[:8] = f.name.encode().ljust(8)
        binding = bytearray(f.block_binding(0) if f.lba_sectors else f.binding(0))
        if f.cylinders:
            check(f.spt<=40 and f.raw_tracks<=255 and f.image_bytes<=1048576
                  and not f.flags & 19 and f.dsm<2048 and not f.boot_psectors,
                  'unsupported FDF layout '+f.name)
            # Maximum sides, density and cylinder validation in CONFIG and BIOS.
            row[13] = (f.sides-1) | (2 if f.flags & 0x80 else 0)
            row[14] = f.cylinders
            binding[16] = f.raw_tracks
            binding[20:20+f.spt] = bytes(f.raw_record_map())
            # Fixed images are changed through MOUNT and an explicit BDOS reset.
            binding[12:14] = bytes(2)
            struct.pack_into('<IB',row,8,f.image_bytes,(f.image_bytes+8191)//8192)
        else:
            # HD512 also has its own native path. A virtual hard drive
            # always uses the image path even for the same DPB.
            sectors = f.image_bytes//512
            # The mounted /FULL writer streams whole 8 KiB clusters.
            check(f.image_bytes%8192==0 and f.cks==0 and f.spt in (64,128,16384)
                  and sectors<=1048576 and sectors*4%f.spt==0,'linear geometry')
            row[15] = {'RAM256': 2, 'ROM384': 3}.get(f.name, 1)
            struct.pack_into('<I',row,8,f.image_bytes)
            struct.pack_into('<HI',row,96,((sectors+15)//16)&65535,sectors)
            struct.pack_into('<H',binding,18,sectors*4//f.spt)
        # Quick format touches exactly DRM+1 directory entries. Each mask
        # describes four 128-byte quarters in a raw USB sector. Linear
        # formats have sector-aligned directories and need no mask table.
        start = f.reserved_records
        count, odd = divmod(f.drm+1,4)
        check(not odd and count and (start+count)*128 <= f.image_bytes, 'bad directory extent')
        if f.cylinders:
            perm = f.raw_record_map()
            records = [(r//f.spt)*f.spt+perm[r%f.spt] for r in range(start,start+count)]
            first, last = min(records)//4, max(records)//4
            check(last-first < 22 and len(set(records)) == count, 'directory mask capacity')
            for r in records:
                row[106 + r//4 - first] |= 1 << (r%4)
            span = last-first+1
        else:
            check(not (start%4 or count%4), 'unaligned linear directory')
            first, span = start//4, count//4
        struct.pack_into('<HH',row,102,first,span)
        row[16:80] = binding
        row[80:96] = (str(f.image_bytes//1024)+' KiB' if f.cylinders or f.image_bytes < 1048576 else f'{round(f.image_bytes/1048576)} MiB').encode().ljust(16)
        out += row
    check(len(out)<4096,'volume catalogue overlaps large allocation vector')
    return out


def usb_io(source):
    from fixtures.hbios103.bind import splice
    mapping, tail = (SRC/'usb-io.inc').read_text().split('; -- seek --')
    seek, init = tail.split('; -- init --')
    source = source.replace('        CALL DOIO\n        POP DE', '''        INC A
        LD (RAWMODE),A
        XOR A
        CALL DOIO
        PUSH AF
        XOR A
        LD (RAWMODE),A
        POP AF
        POP DE''')
    source = splice(source, '        LD A,(SLOT)\n        CP 3', 'RESERVED:', '')
    # ONLINE is at most 16 and already rejects every out-of-range slot.
    source = source.replace('        CP 16\n        JR NC,INVALID\n        LD C,A','        LD C,A')
    source = splice(source, '        LD A,C\n        CP 3', 'NATIVE:', mapping)
    source = splice(source, 'SEEK:   SET 7,D', '        LD C,A', seek)
    source = source.replace('        LD A,(UNIT)\n        LD C,A\n        LD A,(CMD)',
                            '        LD A,(TARGET)\n        LD C,A\n        LD A,(CMD)')
    source = source.replace('        LD HL,(BUFFER)\n        CALL FW\n        OR A\n        RET', '''        LD HL,(BUFFER)
        CALL FW
        OR A
        RET NZ
CFIN:   LD A,(CNEW)
        LD (CVALID),A
        XOR A
        RET''')
    return source[:source.index('        LD A,(FORMAT)',source.index('READY:'))]+init


def build_disk(work, kit, *, usb=False, linear=False, extra=None):
    def asm(name, origin):
        path = ROOT/'src/banked/romwbw'/(name+'.mac')
        source = path.read_text()
        if name == 'boot' and usb:
            source = source.replace('LD E,3\n','LD E,35\n').replace('        LD A,(UNIT)\n        LD (0900FH)', '''        LD HL,09600H
        LD DE,02000H
        LD BC,04000H
        LDIR
        LD HL,(BASE)
        LD DE,(BASE+2)
        LD A,(UNIT)
        LD C,A
        LD A,(USERID)
        CALL 02000H
        LD A,(UNIT)
        LD (0900FH)''')
        if name == 'io' and usb:
            source = usb_io(source)
        if name == 'volumes':
            source = source.replace('; @volume-sector@',path.with_name('volume-sector.inc').read_text())
            source = source.replace('; @ram-disk@',path.with_name('ram-disk.inc').read_text())
            source = source.replace('; @drive-store@',path.with_name('drive-store.inc').read_text())
            if not linear:
                source = source.replace('; @fat-host@', path.with_name('fat-host.inc').read_text())
            source = source.replace('; @volume-cache@',path.with_name('volume-cache.inc').read_text())
        if linear:
            from build_banked_linear import adapter
            source = adapter(name, source)
        data, labels = assemble(work, shutil.which('z80asm'), name, source, origin)
        if name == 'boot':
            check(labels['BANKSET']-labels['BANKGET'] == 6 and
                  labels['BANKEND']-labels['BANKGET'] == 11, 'common bank routine ABI')
        if name == 'io':
            check(labels['UNIT'] == 0x780f and labels['VECTOR'] == 0x7810 and
                  labels['RESCUE'] == 0x7814 and labels['BASE'] == 0x7815 and
                  labels['COUNT'] == 0x781e and labels['SLOT'] == 0x7822 and
                  labels['FORMAT'] == 0x7823, 'boot unit ABI')
            if usb:
                return data
            mm = select_fdf(ROOT/'metadata/DISK.FDF', 'MMI008')
            ids = tuple(1+(n*6)%26+n//13 for n in range(26))
            ibm = FDFFormat('IBM3740',26,3,7,0,242,63,192,0,16,2,26,0,77,0,ids)
            data = bytearray(data)
            for label, fmt in [('MMBIND', mm), ('IBMBIND', ibm)]:
                start = labels[label]-origin
                data[start:start+64] = fmt.binding(3)
        return data

    boot = asm('boot', 4096)
    if usb and not linear:
        from build_banked_slices import reader, service as native_service
        io = reader(work, False)
    else:
        io = asm('io', 0x7800)
    check(len(io) <= (768 if usb else 896), f'I/O overlaps image inventory ({len(io)})')

    core = (work/'tree/core').read_bytes()
    disk = bytearray((kit/'disks/800/drivea.dsk').read_bytes())
    (work/'a.dsk').write_bytes(disk)
    (work/'diskdefs').write_bytes((ROOT/'sdk/banked/diskdefs').read_bytes()+b'\n'+
                                  (kit/'disks/800/diskdefs').read_bytes()+b'\n'+DISKDEFS.encode())

    def cpm(cmd, fmt, *args):
        subprocess.run([cmd, '-T', 'raw', '-f', fmt, *args], cwd=work, check=True)

    cpm('cpmcp', 'banked', kit/'source/demo/abi2/8000/driveb.dsk', '0:big.com', 'big.com')
    big = (work/'big.com').read_bytes()
    check(len(big) == 63488, 'maximum COM size')
    (work/'over.com').write_bytes(big+bytes(128))
    # Compare two complete CP/M records, independent of host byte-count metadata.
    save_note = (b'CONFIG /SAVE retains drive settings.' if usb else
                 b'Configuration saves are unavailable.')
    (work/'banked.txt').write_bytes((
        b'BetterCP/M Banked 1.0.3 HBIOS study. BASIC console, A: boot.\r\n'
        b'Try BIG, RSX LIST, STAT MEM and OVER (deliberately too large).\r\n'
        b'Use a disposable image. R opens recovery. ' + save_note + b'\r\n').ljust(256, b'\x1a'))
    # Keep the existing MOUNT parser and read-only BDOS query.
    mount = (ROOT/'src/banked/mount-list.mac').read_text()
    mount = mount.replace('        LD A,(80H)', '        JP PARSE', 1)
    mount = mount.replace('        OR A', 'LIST:   LD A,(80H)\n        OR A', 1)
    mount = mount[:mount.index("        ADD A,'a'")] + """        LD A,(REQ+2)
        LD DE,NATIVE
        CP 64
        JR Z,SHOW
        LD DE,FLOPPY
        CP 40
        JR Z,SHOW
        LD DE,ARCHIVE
SHOW:   CALL PRINT
        JR NEXT
""" + mount[mount.index('HOLE:'):]
    mount = mount[:mount.index('TITLE:')] + """TITLE:  DB 'RomWBW boot slice and following volumes',13,10,'$'
SEP:    DB ':  $'
NATIVE: DB 'hd512   8 MiB$'
FLOPPY: DB 'MMI008  800 KiB$'
ARCHIVE: DB 'IBM 3740 read only$'
NL:     DB 13,10,'$'
EMPTY:  DB 'offline$'
HELPMSG: DB 'MOUNT /L or MOUNT D: 104 or MOUNT D: /U$'
REQ:    DS 80,0
        END
"""
    mount = mount[:mount.rindex('        END')] + (SRC/'mount.inc').read_text()
    if usb:
        mount = 'USB EQU 1\n'+(SRC/'fat-mount.mac').read_text()
    if linear:
        cp = ROOT/'src/banked/cpmsim'
        mount = (cp/'linear-mount.mac').read_text()
    if usb:
        marker = '        LD A,(80H)'
        mount = mount.replace(marker, (ROOT/'src/banked/cli-spaces.inc').read_text()+'\n'+marker, 1)
    (work/'mount.com').write_bytes(assemble(work, shutil.which('z80asm'), 'mount', mount, 256)[0])
    files = work/'files'
    files.mkdir()
    if usb:
        reboot = (ROOT/'src/banked/reboot.mac').read_text()
        (files/'reboot.com').write_bytes(assemble(work, shutil.which('z80asm'), 'reboot',
            f'ROMWBW EQU {int(not linear)}\n'+reboot, 256)[0])
        if not linear:
            shutil.copy(work/'tree/assign.com',files/'assign.com')
    cpm('cpmcp', 'a', 'a.dsk', '0:*', files)
    # EXIT halts cpmsim. Keep the other distribution files.
    if not linear:
        (files/'exit.com').unlink()
    from build_fdf_catalog import catalogue_payload
    (files/'disk.fdb').write_bytes(volume_fdb() if usb else catalogue_payload())
    for name in ('tree/config.com', 'tree/dup.com', 'tree/stat.com', 'tree/info.com', 'mount.com', 'banked.txt', 'big.com', 'over.com'):
        shutil.copy(work/name, files)
    if usb:
        shutil.copyfile(work/'tree/dir.com',files/'dir.com')
        for name in ('FDB.COM','FDBVIEW.OVL'):
            shutil.copyfile(work/'tree/volume-tools'/name,files/name.lower())
    if usb:
        from banked_release_media import prepare
        prepare(work, files, linear)
    payload = [(f.name, f.read_bytes()) for f in sorted(files.iterdir())]
    raw = bytearray(image(bytes(20480), boot, payload + (extra or [])))
    check(len(core) <= DIRECTORY-32768, 'reserved track overflow')
    raw[4096:5120] = io.ljust(1024, b'\0')
    raw[5120:5248] = core[:128]
    if usb:
        helper = (work/'tree/pin.bin').read_bytes()
        check(0<len(helper)<=224, 'pin helper exceeds private I/O buffer')
        raw[4096+0x320:4096+0x320+len(helper)] = helper
        service = asm('volumes',0x2000) if linear else native_service(work, False, engineering=True)
        check(len(service)<=8192,'volume cache code overlaps bitmap')
        check(not any(service[4096:4352]), 'volume service overlaps bootstrap rows')
        check(not any(service[0xf80:0x1000]), 'volume code overlaps RAM geometry')
        raw[5632:5632+len(service)] = service
        raw[9600:9728] = catalogue(reference='RAM256')
        table = catalogue(bootstrap=True)
        raw[9728:9728+len(table)] = table
    raw[32768:32768+len(core)] = core
    if linear:
        for name,offset,limit in [('linear-boot',0,128),('linear-gate',512,512)]:
            part = assemble(work, shutil.which('z80asm'), name,
                            (cp/(name+'.mac')).read_text(),0 if not offset else 0xfe00)[0]
            check(len(part)<=limit,'cpmsim boot overflow')
            raw[offset:offset+len(part)] = part
    return bytes(raw)


def ide_header(raw, slices=1):
    # EmulatorKit ide.c uses a magic sector and an ATA IDENTIFY sector.
    # Disk LBA 0 follows these two host-only sectors.
    check(len(raw) == 260*4*16*512, 'expected one hd512 slice')
    words = [0]*256
    words[0] = 0x8040
    words[1] = words[54] = 260*slices
    words[3] = words[55] = 4
    words[6] = words[56] = 16
    sectors = len(raw)//512*slices
    words[8] = words[57] = words[60] = sectors & 65535
    words[58] = words[61] = sectors >> 16
    words[49] = 1 << 9
    words[53] = 1
    return b'1DED15C0'.ljust(512, b'\0') + struct.pack('<256H', *words)


def profile(work, tree, assembler, stock, count):
    """Reassemble only the HBIOS bank. Preserve the release loader and ROM disk."""
    source = work/'Source'
    bios = source/'HBIOS'
    if not source.exists():
        shutil.copytree(tree/'Source/HBIOS', bios)
        shutil.copyfile(tree/'Source/ver.inc', source/'ver.inc')
    (bios/'build.inc').write_text(
        '#DEFINE TIMESTAMP "2026-03-28"\n#DEFINE CONFIG "RCZ80_std"\n'
        '#INCLUDE "Config/RCZ80_std.asm"\n'
        f'APP_BNKS .SET {count}\n')
    subprocess.run([assembler, '-dROMBOOT', 'hbios.asm', 'profile.bin', 'profile.lst'],
                   check=True, cwd=bios)
    bank = bytearray((bios/'profile.bin').read_bytes())
    check(len(bank) == 32768, 'HBIOS bank length')
    check(bank[0x1e0:0x1e2] == bytes([0x8c-count, count]), 'unexpected HBIOS profile')
    bank[-1] = -sum(bank[:-1]) & 255
    rom = work/f'rc{count}.rom'
    rom.write_bytes(bank + stock.read_bytes()[32768:])
    return rom


def reject_media(work, rc, rom, ide):
    """The host emulator filters bad sizes before boot. Exercise the loader on RC2014."""
    disk = work/'invalid.ide'
    for case in ('short', 'mbr'):
        data = bytearray(ide)
        if case == 'short':
            # Remove one 64-sector cylinder and update ATA IDENTIFY.
            for word in (1, 54):
                struct.pack_into('<H', data, 512+word*2, 259)
            for word in (8, 57, 60):
                struct.pack_into('<H', data, 512+word*2, 259*64)
            del data[-32768:]
        else:
            data[1024+510:1024+512] = bytes.fromhex('55AA')
        disk.write_bytes(data)
        cmd = [str(rc), '-b', '-a', '-f', '-r', str(rom), '-i', disk.name]
        term = Terminal(rc, work, command=cmd)
        try:
            term.expect(r'Boot \[H=Help\]:')
            time.sleep(0.4)
            os.write(term.master, b'2')
            time.sleep(0.12)
            os.write(term.master, b'\r')
            term.expect('Booting Disk Unit 2, Slice 0')
            term.expect(r'entry @ 0x1000\][.]+!', 5)
        finally:
            term.close()
            (work/f'{case}-boot.log').write_bytes(term.data)
        check(disk.read_bytes() == data, f'{case} refusal modified media')


def test(work, host, raw, rc=None, rom=None, count=3):
    prefix = ('rc-' if count == 3 else f'rc{count}-') if rc else ''
    # Add the boundary probe only to the test copy.
    drives = 16 if rc and count == 3 else 1
    scratch = work/'test.dsk'
    scratch.write_bytes(raw)
    for probe_name in ('edge', 'caps'):
        code = f'DRIVES EQU {drives}\n' + (SRC/(probe_name+'.mac')).read_text()
        probe, _ = assemble(work, shutil.which('z80asm'), probe_name, code, 256)
        filename = probe_name+'.com'
        (work/filename).write_bytes(probe)
        subprocess.run(['cpmcp', '-T', 'raw', '-f', 'bettercpm-romwbw', scratch, filename,
                        '0:'+filename], cwd=work, check=True)
    data = bytearray(scratch.read_bytes())
    slot = DIRECTORY + 511*32
    check(data[slot] == 0xe5 and data[-4096:] == b'\xe5'*4096, 'edge probe overlap')
    data[slot:slot+32] = struct.pack('<B11s4BH14x', 0, b'LAST    DAT', 0, 0, 0, 32, 2047)
    data[-128:] = b'Z'*128
    data[4096+30] = drives
    raw = bytes(data)
    # Slice 4 crosses the 16-bit LBA boundary. Guard both neighbors.
    index = 4 if rc and count == 7 else 0
    header = ide_header(raw, index+2 if index else drives) if rc else b''
    header += b'G'*(SIZE*index)
    tail = bytearray(b'T'*SIZE if index else b'')
    for drive in range(1, drives):
        volume = bytearray(b'\xe5'*SIZE)
        volume[slot:slot+32] = data[slot:slot+32]
        volume[-128:] = bytes([90+drive])*128
        tail.extend(volume)
    disk = work/(prefix+'study.img')
    disk.write_bytes(header+raw+tail)
    decoy = work/'decoy.img'
    blank = bytes(len(raw))
    decoy.write_bytes(blank)
    passed = []
    rescue = len(header)+4096+20
    for cycle, unit in enumerate((2, 2, 2) if rc else (3, 2, 2), 1):
        if cycle == 2:
            # One-shot request in the private I/O image, just like the launcher.
            with disk.open('r+b') as f:
                f.seek(rescue)
                f.write(b'R')
        if cycle == 3:
            # Preserve the two-boot persistence evidence before injecting a fault.
            contents = disk.read_bytes()
            check(contents[rescue] == ord('R'), 'boot request changed on disk')
            contents = contents[:rescue]+bytes(1)+contents[rescue+1:]
            damaged = bytearray(header+raw+tail)
            records = [i for i in range(32768, DIRECTORY, 128) if raw[i:i+4] == b'BCST']
            check(len(records) == 1, 'ambiguous startup record')
            damaged[len(header)+records[0]+12] ^= 1
            disk.write_bytes(damaged)
        if rc:
            cmd = [str(rc), '-b', '-a', '-f', '-r', str(rom), '-i', disk.name]
        else:
            # Move the disk between controllers. Never write to a stale unit.
            cmd = [str(host/'romwbw_emu'), '--romwbw='+str(host/'emu_avw.rom'),
                   f'--disk{unit-2}=study.img', f'--disk{3-unit}=decoy.img',
                   f'--boot={unit}', '--no-config', '--strict-io', '--escape=none',
                   '--max-instructions=800000000']
        term = Terminal(Path(cmd[0]), work, command=cmd)

        def type_line(command):
            if rc and len(command) > 24:
                # Drain the CCP's full-line redraws before the PTY fills.
                term.type_command(command)
            elif rc:
                for byte in (command+'\r').encode():
                    os.write(term.master, bytes([byte]))
                    time.sleep(0.065)
            else:
                os.write(term.master, (command+'\r').encode())

        try:
            if rc:
                term.expect(r'RomWBW HBIOS v3[.]6[.]0')
                term.expect(r'RCBus \[RCZ80_std\] Z80')
                term.expect('ROM VERIFY: .*PASS')
                term.expect('ACIA0: .*115200')
                term.expect(f'RAMDISK={(11-count)*32}KB')
                term.expect(r'Disk 2 +IDE0: +Hard Disk +[0-9]+MB,LBA')
                term.expect(r'Boot \[H=Help\]:')
                time.sleep(0.35)  # ROM flushes input as the menu opens
                type_line(f'2.{index}' if index else '2')
            term.expect(f"Booting Disk Unit {unit}, Slice {index}")
            if count < 3:
                term.expect('Banked needs 3 HBIOS application banks!')
                check(disk.read_bytes() == header+raw, 'short bank boot wrote to disk')
                return []
            term.expect('R: recovery  Enter: boot')
            menu = r'\[V\]erify .*\[H\]alt > '
            if cycle == 2:
                term.expect('BetterCP/M Banked recovery')
                term.expect(menu)
                os.write(term.master, b'v')
                term.expect(f'A: HBIOS unit 0x{unit:02X}')
                term.expect('Startup enabled')
                term.expect('Checks passed')
                term.expect(menu)
                passed.append([cycle, 'recovery V', 'boot unit and checks passed'])
                os.write(term.master, b'l')
                term.expect(r'Startup log[\r\n]+Verify[\r\n]+Checks passed')
                term.expect(menu)
                passed.append([cycle, 'recovery L', 'verify recorded'])
                os.write(term.master, b'b')
                term.expect('Checks passed')
            if cycle == 3:
                term.expect('BetterCP/M Banked recovery')
                term.expect('Startup failed')
                term.expect(menu)
                os.write(term.master, b'l')
                term.expect(r'Startup log[\r\n]+Normal boot[\r\n]+Startup failed')
                term.expect(menu)
                passed.append([cycle, 'bad startup checksum', 'automatic recovery and log'])
                os.write(term.master, b'm')
                term.expect('Startup skipped')
                term.expect('Using installed drive defaults')
                term.expect('Checks passed')
                term.expect(r'\rA0>  \rA0> ')
                check(b'Named-directory set loaded' not in term.data, 'minimal ran startup')
                type_line('big')
                term.expect('62 KiB COM passed')
                term.expect(r'\rA0>  \rA0> ')
                passed.append([cycle, 'recovery M', 'minimal boot and 62 KiB COM passed'])
                continue
            term.expect('BetterCP/M Banked 1.0.3 HBIOS study')
            term.expect('Named-directory set loaded')
            term.expect(PROMPT)
            if cycle == 2:
                passed.append([cycle, 'recovery B', 'normal startup returned to ROOT'])

            def send(command, marker):
                type_line(command)
                term.expect(marker, 45 if command == 'edge' else 8)
                term.expect(PROMPT, 8)
                passed.append([cycle, command, marker])

            send('big', '62 KiB COM passed')
            send('rsx list', r'NDR +2[.]0[\s\S]*TPA available: 62K')
            send('over', 'FILE WILL NOT FIT')
            banks = rf'RAM banks: 16 x 32 KiB = 512 KiB total +HBIOS application banks: {count}\b'
            marker = banks + r'[\s\S]*63488 bytes[\s\S]*FE00-FFFF +512 +HBIOS proxy'
            send('stat mem', marker)
            type_line('stat mem /pause')
            term.expect(marker, 12)
            term.expect('-- More --', 12)
            os.write(term.master, b' ')
            term.expect('Maximum loadable COM: 63488 bytes', 12)
            term.expect(PROMPT, 12)
            passed.append([cycle, 'stat mem /pause', 'bank counts, paging and maximum COM'])
            if cycle == 1:
                # RC2014 exercises D on the same CF as A. The host trial
                # has just one slice and boots on a different unit.
                before_checks = digest(disk)
                target = 'D' if drives == 16 else 'A'
                description = rf'{target}: +HD512 +8 MiB .fixed. +unit {unit} +slice {index+ord(target)-65}\b'
                for command, marker in (
                        ('config /show', description),
                        (f'config /logical={target} /physical={unit} /format=mmf046', 'Incompatible format'),
                        (f'config /logical={target} /physical={unit} /format=hd512', 'Native HD512 already assigned'),
                        (f'config /logical={target} /physical=0 /format=hd512', 'Different HBIOS unit'),
                        (f'dup /format {target}:', 'DUP needs a writable floppy image'),
                        ('caps', 'Fixed slices passed'),
                        ('config /show', description)):
                    type_line(command)
                    term.expect(marker, 12)
                    term.expect(PROMPT, 10)
                check(digest(disk) == before_checks, 'capability test modified media')
                passed.append([cycle, 'device capabilities', 'CONFIG, DUP, BIOS and unchanged media'])
                send('edge', 'Final record passed')
                send('pip proof.txt=banked.txt[O]', '')
            send('type proof.txt', 'BetterCP/M Banked 1.0.3')
            send('big', '62 KiB COM passed')
            send('ver', 'BetterCP/M Banked 1.0.3')
        finally:
            term.close()
            (work/f'{prefix}boot{cycle}.log').write_bytes(term.data)
        if not rc:
            check(decoy.read_bytes() == blank, 'non-boot disk modified')
    check(decoy.read_bytes() == blank, 'recovery changed non-boot disk')
    check(disk.read_bytes()[:len(header)+DIRECTORY] == damaged[:len(header)+DIRECTORY],
          'minimal boot changed damaged system area')
    check(contents.startswith(header), 'IDE header or earlier slice overwritten')
    after = contents[len(header):len(header)+SIZE]
    for drive in range(1, drives):
        tail[drive*SIZE-128:drive*SIZE] = bytes([165-drive])*128
    check(contents[len(header)+SIZE:] == tail, 'data slices or guard changed unexpectedly')
    check(after[-4096:-128] == raw[-4096:-128] and after[-128:] == b'\xa5'*128,
          'wrong final record or deblocking damage')
    check(disk.read_bytes() == damaged, 'minimal boot changed media')
    check(raw[:DIRECTORY] == after[:DIRECTORY], 'system tracks changed')
    check(len(after) == SIZE, 'slice size changed')
    (work/'after.dsk').write_bytes(after)
    for f in ('banked.txt', 'proof.txt'):
        subprocess.run(['cpmcp', '-T', 'raw', '-f', 'bettercpm-romwbw', 'after.dsk', '0:'+f, f], cwd=work, check=True)
    check((work/'banked.txt').read_bytes() == (work/'proof.txt').read_bytes(), 'PIP mismatch')
    return passed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path)
    parser.add_argument('host', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--rc2014', type=Path, help='EmulatorKit rc2014 executable')
    parser.add_argument('--rc-rom', type=Path, help='unmodified RomWBW 3.6.0 RCZ80_std.rom')
    parser.add_argument('--romwbw-tree', type=Path, help='extracted RomWBW 3.6.0 source tree')
    parser.add_argument('--uz80as', type=Path, help='RomWBW uz80as executable')
    args = parser.parse_args()
    if bool(args.romwbw_tree) != bool(args.uz80as) or (args.romwbw_tree and not args.rc2014):
        parser.error('profile tests need --romwbw-tree, --uz80as, --rc2014 and --rc-rom')
    if bool(args.rc2014) != bool(args.rc_rom):
        parser.error('--rc2014 and --rc-rom are required together')
    if args.rc2014:
        check(digest(args.rc_rom) == 'd05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb',
              'unexpected RCZ80_std firmware')
    host, kit = args.host.resolve(), args.kit.resolve()
    for path, expected in (
        (kit/'disks/800/drivea.dsk', '6d2893fb50831e3beb3d12e573b40da835336c119cfd0e51f681af48bb086300'),
        (host/'romwbw_emu', 'ef364369012ee2a6f2bfb685c4249da120bb52d30ad5feb9cee235c882dc4474'),
        (host/'emu_avw.rom', '4b11402a29fad22de304775b7c415eb6a74600df06bd57828b9931a7e9693258'),
    ):
        check(digest(path) == expected, f'Unexpected input {path}')
    args.output.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        os.environ['XDG_CONFIG_HOME'] = str(work/'config')
        report = link(work, kit)
        raw = build_disk(work, kit)
        checks = test(work, host, raw)
        (args.output/'Banked-HBIOS.img').write_bytes(raw)
        shutil.copy2(SRC/'Run-Banked-HBIOS.command', args.output)
        record = dict(format='wbw_hd512', allocation_bytes=SIZE-DIRECTORY,
                      boot_units=[3, 2, 2], checks=checks, common=report['common'], bound=report['bound'],
                      free=0xfdf5-report['entry_guard']-32, image=sha256(raw).hexdigest(),
                      rom=digest(host/'emu_avw.rom'), simulator=digest(host/'romwbw_emu'),
                      big=digest(work/'big.com'))
        if args.rc2014:
            rc, rom = args.rc2014.resolve(), args.rc_rom.resolve()
            rc_checks = test(work, host, raw, rc, rom)
            check(rc_checks == checks, 'RC2014 qualification differs')
            reject_media(work, rc, rom, ide_header(raw)+raw)
            boot = bytearray(raw)
            boot[4096+30] = 16
            ide = ide_header(raw, 16)+boot+b'\xe5'*(15*SIZE)
            shutil.copy2(SRC/'sigm_media.py', args.output)
            (args.output/'Banked-RC2014.ide').write_bytes(ide)
            shutil.copy2(SRC/'Run-Banked-RC2014.command', args.output)
            record['rc2014'] = dict(native_drives=16, final_records_verified=16, boot_units=[2, 2, 2], rom=digest(rom), simulator=digest(rc),
                                    image=sha256(ide).hexdigest(), matched_checks=len(rc_checks))
            print('RC2014 PASS', len(rc_checks), 'checks')
            if args.romwbw_tree:
                profiles = {}
                for count in (3, 2, 7):
                    alt = profile(work, args.romwbw_tree, args.uz80as.resolve(), rom, count)
                    if count == 3:
                        check(alt.read_bytes() == rom.read_bytes(), 'stock ROM rebuild differs')
                        continue
                    trial = test(work, host, raw, rc, alt, count)
                    check([c[:2] for c in trial] == ([c[:2] for c in checks] if count >= 3 else []),
                          'unexpected alternate firmware checks')
                    profiles[str(count)] = dict(rom=digest(alt), first_bank=0x8c-count,
                                                boot_slice=4 if count == 7 else 0, refused=count < 3, checks=len(trial))
                    print('RC2014 PASS', count, 'application banks', flush=True)
                record['rc2014']['alternate_profiles'] = profiles
        (args.output/'result.json').write_text(json.dumps(record, indent=2)+'\n')
        for log in work.glob('*boot*.log'):
            shutil.copyfile(log, args.output/log.name)
        print('PASS', len(checks), 'checks,', record['free'], 'bytes free below proxy')
