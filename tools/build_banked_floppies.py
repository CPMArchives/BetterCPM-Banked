"""Assemble cpmsim 1.0.3 floppy sets from an extracted RC1 and a private staging tree."""
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
from math import ceil
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def change(path, old, new):
    text = path.read_text()
    if old not in text:
        raise ValueError((path, old))
    path.write_text(text.replace(old, new))


def stage(tree):
    # Confine changes to the isolated 1.0.3 build. Preserve all earlier profiles.
    from build_banked_utilities import build
    build(tree)
    b = tree/'src/banked'
    # Logical A uses physical unit 0. The boot reader expects conventional
    # 26 x 128 addressing. Restore it after every mapped transfer.
    change(tree/'tools/build_banked.py','(index or 15)', 'index')
    change(tree/"tools/build_banked.py","if (fmt.raw_tracks, fmt.sector_bytes) != expected[self.media[letter]]:", "if fmt.name not in ('ROOT', 'TOOLS') and (fmt.raw_tracks, fmt.sector_bytes) != expected[self.media[letter]]:")
    change(tree/'tools/build_banked.py', "source = source.replace(unit, '        OR A\\n        JP Z,Z_BADIX\\n' + unit)",
           "# Unit 0 is the integrated A volume.")
    (b/'ccs-slice.inc').write_text('        LD (ZP_TRACK),A\n')
    change(tree/'src/platform/z80pack/disk.mac','        IN A,(14)\n        PUSH AF',
           '        IN A,(14)\n        PUSH AF\n        LD A,12\n        OUT (18),A\n        XOR A\n        OUT (19),A')
    mapper = tree/'src/platform/z80pack/disk.mac'
    enable = '        LD A,12\n        OUT (18),A\n        LD A,1\n        OUT (19),A'
    change(mapper,enable,'')
    change(mapper,'        LD A,(ZP_COMMAND)\n        OUT (13),A',enable+'\n        LD A,(ZP_COMMAND)\n        OUT (13),A')
    # DUP reads the track count and side convention from the live binding.
    # Preserve its existing refusal to overwrite physical units 0 and 1.
    dup = b/'dup.mac'
    text = dup.read_text()
    start = text.index('        OR A\n        JP Z,BAD',text.index('QUERY:'))
    stop = text.index('SIZE:   LD (TRACKS)',start)
    dup.write_text(text[:start]+'''        CP 16
        JP NC,BAD
        LD DE,16
        ADD HL,DE
        LD A,(HL)
        INC HL
        INC HL
        INC HL
        BIT 6,(HL)
        JR Z,SIZE
        ADD A,A
''' + text[stop:].replace('B: protection','A/B protection'))
    change(b/'drive-query.mac','LD HL,SLICE_TRACKS','LD HL,0')
    change(b/'saved-map.mac','VALID:  LD A,(STAGE+17)','VALID:  LD A,(STAGE+16)\n        OR A\n        RET NZ\n        LD A,(STAGE+17)')
    change(b/'launch.mac','LD E,1\n        LD C,14','LD E,0\n        LD C,14')
    change(b/'launch.mac','LD E,31','LD E,0')
    change(b/'prompt.inc','LD E,31','LD E,0')
    change(b/'prompt.inc',"DB 2,'PROMPT","DB 1,'PROMPT")
    change(b/'config-prompt.inc',"DB 2,'PROMPT","DB 1,'PROMPT")
    change(b/'config-prompt.inc','B0:', 'A0:')
    change(b/'var-file.mac','B0:', 'A0:')
    change(b/'batchinput.mac',"DB 2,'$$$     SUB'", "DB 1,'$$$     SUB'")
    change(b/'ccp.mac','LD      A,2                     ; B0 queue on raw A','LD      A,1                     ; A0 queue')
    change(b/'console.mac','LD HL,0201H','LD HL,0101H')
    change(tree/'tools/build_banked_commands.py','B0:EXIT','A0:EXIT')
    change(b/'config-show.mac','LD E,31','LD E,0')
    change(b/'config-show.mac',"DB 2,'STARTUP","DB 1,'STARTUP")
    change(b/'config-show.mac','B31:', 'A0:')
    change(b/'config-show.mac','B0:DEV','A0:DEV')
    change(b/'config-show.mac','B0:INFO','A0:INFO')
    change(b/'config-show.mac','Check disk B','Check disk A')
    change(b/'info-variables.mac','B: utilities   C: documentation   D: examples','A0: system   TYPE A0:BANKED.TXT for disk layout')
    shutil.copyfile(b/'standard141-version.inc',tree/'src/utilities/common/version.inc')


def geometry(row, volume):
    from fdf_format import FDFFormat
    size, tracks, block, entries = (row[k] for k in ('kib','tracks','block','entries'))
    track = int(size*1024)//tracks
    sector = 512 if track%512==0 else 256
    n = track//sector
    off = volume['off']
    blocks = (tracks-off)*track//block
    directory = ceil(32*entries/block)
    if n>32 or blocks>1024:
        raise ValueError(size)
    return FDFFormat('ROOT' if volume['area'][0] == 'A' else 'TOOLS', track//128,
                     (block//128).bit_length()-1, block//128-1,
                     block//(1024 if blocks<=256 else 2048)-1,blocks-1,entries-1,
                     256-(256>>directory),0,entries//4,off,n,
                     2 if sector==512 else 1,tracks,0,tuple(range(1,n+1)))


def startup(row):
    prefix = 'A0:NDR /LOAD A0:SYSTEM.NDR\r\nA0:'+row['path']+'\r\n'
    names = bytearray(b'BNDR\x01\x20\x08\x0a'.ljust(384,b'\0'))
    for i,d in enumerate(row['disks']):
        names[64+10*i:74+10*i] = d['name'].encode().ljust(8)+bytes([i+1,0])
    return prefix, names


def generate(kit, dest, row, work):
    import build_banked_modules as modules
    import build_banked as base
    import fdf_format
    from plan_banked_floppies import run
    from hashlib import sha256
    b = ROOT/'src/banked'
    volumes = row['disks']
    size = row['kib']
    def unit(filename):
        return next(i+1 for i,d in enumerate(volumes) if filename in d['files'])
    prefix, names = startup(row)
    # Installation and BCST records immediately follow the VAR helper.
    base.install_banked.OFFSET = (modules.VAR_RECORD+modules.VAR_SECTORS)*128
    base.STARTUP = base.install_banked.OFFSET//128+1
    formats = [geometry(row,v) for v in volumes]
    change(b/'config-show.mac',"DB 'B0:PATH B0:',13,10",
           "DB '"+prefix.rstrip().replace('\r\n',"',13,10,'")+"',13,10")
    change(b/'config-show.mac',"DB 2,'FDB",f"DB {unit('FDB.COM')},'FDB")
    change(b/'config-show.mac','B0:FDB.COM',volumes[unit('FDB.COM')-1]['area']+'FDB.COM')
    menu = b/'config-show.mac'
    maximum = min(64, 128-len(prefix)-len('A0:DEV LST=CRT\r\n')-3)
    change(menu,'CP 65',f'CP {maximum+1}')
    change(menu,'LD B,65',f'LD B,{maximum+1}')
    change(menu,'1-64 characters',f'1-{maximum} characters')
    change(menu,"FORMAT: DB 'MMF017  360 KiB$'",f"FORMAT: DB 'ROOT   {size} KiB$'")
    change(menu,"NAMEI:  DB 'MMI008  800 KiB$'",f"NAMEI:  DB 'DATA   {size} KiB$'")
    change(menu,"NAMEF:  DB 'MMF055  320 KiB$'","NAMEF:  DB 'MMF017  360 KiB$'")
    change(menu,"UNKNOWN: DB 'unknown$'","UNKNOWN: DB 'MMF055  320 KiB$'")
    class Floppy(modules.Builder):
        def private_drives(self, g):
            for i, fmt in enumerate(formats):
                self.volumes[base.LETTERS[i]] = fmt
            super().private_drives(g)
    assembler = Path(shutil.which('z80asm'))
    builder = Floppy(kit/'source/profile',work,assembler,recovery=True,
                     separate_mapper=True,drive_map=base.LETTERS,
                     saved_media='14=MMF055',demo=kit/'source/demo')
    report = builder.build(2,0x8000,'A0:SUBMIT STARTUP',installable=True)
    stat = builder.recovery_stat(report)
    data = work/'payload'
    data.mkdir()
    src = kit/'factory/basic/abi2/8000'
    defs = work/'diskdefs'
    defs.write_text(''.join(base.disk_definition(fdf_format.select_fdf(ROOT/'metadata/DISK.FDF',f),f)
                             for f in ['MMI008','MMF055']))
    for drive,fmt in [('b','MMI008'),('c','MMF055'),('d','MMI008')]:
        run(work,'cpmcp',fmt,src/f'drive{drive}.dsk','0:*',data)
    def put(file, content):
        (data/file).write_bytes(content)
    put('system.ndr',names)
    put('startup.sub',(prefix+'A0:INFO\r\n').encode().ljust(128,b'\x1a'))
    import build_help, build_fdb, build_noah
    utilities = ROOT/'src/utilities'
    change(utilities/'help.mac','default_path: DB 1,3,0',f"default_path: DB 1,{unit('HELP.LBR')},0")
    output = ROOT/'build/utilities'
    build_help.assemble_reader(assembler,output)
    from banked_cli import frontend
    from banked_disk_ui import dup
    from check_banked_calls import assemble
    import build_dlink
    put('dup.com',assemble(output,assembler,'dup',frontend(ROOT,'DUP',dup()),256)[0])
    link = unit('LINK.COM')
    change(utilities/'dlink.mac',"DB 2,'LINK    COM'",f"DB {link},'LINK    COM'")
    change(utilities/'dlink.mac','B0:LINK.COM',volumes[link-1]['area']+'LINK.COM')
    put('dlink.com',build_dlink.build(assembler,output))
    subjects = ROOT/'src/help'
    locations = {n:d['area'] for d in volumes for n in d['files']}
    example = locations['ASK.SUB']
    topics = {
        'CONFIG': """# CONFIG - Active drives and saved maps
Use A and B for startup and list routing. Save with S. Use F to save
the prompt. C and D inspect formats. E opens FDB on the format disk.
CONFIG /SHOW lists drives. Keep the system and utility slots fixed.
At boot press R for recovery. V verifies and M skips startup.
""",
        'INFO': '# INFO - Getting started\nType TYPE A0:BANKED.TXT for your disk layout.\n',
        'MOUNT': '# MOUNT - Backing files\nMOUNT /L lists images. Stop cpmsim before changing disks.\n',
        'PATH': '# PATH - Command search\nRestore the default order with A0:'+row['path']+'\n',
        'NDR': '# NDR - Named directories\nNDR lists names. Restore them with NDR /LOAD A0:SYSTEM.NDR.\n',
        'HELP': '# HELP - Command topics\nTry HELP STAT or HELP PIP. Q returns to the prompt.\n',
        'SUBMIT': f'# SUBMIT - Batch commands\nSwitch to {example} and run SUBMIT ASK. Keep A writable for the queue.\n',
        'XSUB': f'# XSUB - Batch input\nAt {example} run SUBMIT ASK to see XSUB supply two replies.\n',
    }
    for topic in subjects.glob('*.HLP'):
        text = topics.get(topic.stem,topic.read_text())
        def locate(m):
            return locations.get(m[1]+'.COM',locations.get(m[1]+'.FDB','B0:'))+m[1]
        text = re.sub(r'B0:([A-Z0-9]+)',locate,text).replace('B is protected','A and B are protected')
        text = text.replace('overlay from B0','overlay from '+locations['NOAH.OVL'][:2])
        text = text.replace('A0:README.TXT','A0:BANKED.TXT')
        topic.write_text(text)
    put('help.lbr',build_help.help_library(subjects))
    put('readme.txt',f'At {example} run SUBMIT ASK. Restore names with NDR /LOAD A0:SYSTEM.NDR.\r\n\x1a'.encode())
    put('help.com',(output/'HELP.COM').read_bytes())
    if unit('FDB.COM')==1:
        change(utilities/'disk/fdbsession.inc','DISKNAME:DB 2,','DISKNAME:DB 1,')
        change(utilities/'disk/fdbviewload.inc','VIEWFCB:DB 2,','VIEWFCB:DB 1,')
        build_fdb.build(assembler,output)
        for name in ('FDB.COM','FDBVIEW.OVL'):
            put(name.lower(),(output/name).read_bytes())
    if unit('NOAH.COM')!=2:
        change(utilities/'common/noahresident-data.inc','NR_DEFPATH: DB 2,0',
               f"NR_DEFPATH: DB {unit('NOAH.OVL')},0")
        build_noah.build(assembler,output)
        for name in ('NOAH.COM','NOAH.OVL'):
            put(name.lower(),(output/name).read_bytes())
    put('stat.com',stat)
    put('info.com',builder.assemble('info',0x100,includes={})[0])
    includes = {'profile-name.inc':base.directives(b'Floppy\r\n$'),
                'profile-binding.inc':base.directives(formats[0].binding(0)[1:]),
                'mmi-binding.inc':base.directives((formats[1] if len(formats)>1 else formats[0]).binding(1)[1:]),
                'mmf-binding.inc':base.directives(builder.format.binding(1)[1:])}
    put('config.com',builder.assemble('config-show',0x100,includes=includes)[0])
    submit = (data/'submit.com').read_bytes()
    assert submit.count(b'\x02$$$     SUB')==1
    put('submit.com',submit.replace(b'\x02$$$     SUB',b'\x01$$$     SUB'))
    labels = '  '.join(d['area']+' ['+d['name']+']' for d in volumes)
    put('banked.txt',('BetterCP/M Banked 1.0.3 RC2 | cpmsim\r\n'+labels+'\r\n'+row['path']+
        '\r\nTry DIR, STAT MEM /PAUSE, HELP STAT or CONFIG. EXIT halts cpmsim.\r\n'
        'At boot press R for recovery. V verifies, L shows the log, M skips startup.\r\n\x1a').encode())
    dest.mkdir()
    for i,vol in enumerate(volumes):
        letter = base.LETTERS[i].lower()
        fmt = formats[i]
        with defs.open('a') as f:
            f.write(base.disk_definition(fmt,letter))
        disk = dest/f'drive{letter}.dsk'
        reserved = fmt.reserved_records*128
        raw = bytearray(b'\xe5'*fmt.image_bytes)
        if not i:
            assert max(c['offset']+c['size'] for c in report['components'].values())<=reserved
            raw[:reserved] = builder.disk[:reserved]
        disk.write_bytes(raw)
        files = [data/n.lower() for n in vol['files']]
        run(work,'cpmcp',letter,disk,*files,'0:')
        out = work/letter
        out.mkdir()
        run(work,'cpmcp',letter,disk,'0:*',out)
        for file in files:
            if file.read_bytes()!=(out/file.name).read_bytes():
                raise ValueError(file)
        used = sum(ceil(f.stat().st_size/fmt.block_bytes) for f in files)
        vol['used'] = used*fmt.block_bytes//1024
        vol['free'] = (fmt.dsm+1-fmt.directory_blocks-used)*fmt.block_bytes//1024
        vol['sha256'] = sha256(disk.read_bytes()).hexdigest()
        vol['slots'] = sum(u!=229 for u in disk.read_bytes()[reserved:reserved+32*row['entries']:32])
        if vol['free']<4 or vol['slots']+2>row['entries']:
            raise ValueError((letter,vol['free'],vol['slots']))
        if set(x.name for x in out.iterdir())!={x.name for x in files}:
            raise ValueError('directory mismatch')
        print(letter,vol['used'],vol['free'])
    (dest/'diskdefs').write_text(''.join(base.disk_definition(fmt,base.LETTERS[i].lower())
                                         for i,fmt in enumerate(formats)))
    if sorted(f.name.upper() for f in data.iterdir())!=sorted(n for v in volumes for n in v['files']):
        raise ValueError('inventory mismatch')
    (dest/'inventory.json').write_text(json.dumps(row,indent=2)+'\n')


if __name__=='__main__':
    mode, kit, dest = sys.argv[1:]
    kit,dest = Path(kit).resolve(),Path(dest).resolve()
    if mode=='build':
        from plan_banked_floppies import plan
        dest.mkdir()
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            rows = plan(kit,work)
            (dest/'layout.json').write_text(json.dumps(rows,indent=2)+'\n')
            tree = work/'stage'
            stage(tree)
            for row in rows:
                key = str(row['kib'])
                build = work/key
                shutil.copytree(tree,build)
                subprocess.run([sys.executable,'-B',build/'tools'/Path(__file__).name,
                                key,kit,dest/key],check=True)
                shutil.rmtree(build)
            results = [json.loads((dest/str(r['kib'])/'inventory.json').read_text()) for r in rows]
            (dest/'layout.json').write_text(json.dumps(results,indent=2)+'\n')
    elif mode=='stage':
        stage(dest)
    else:
        row=next(r for r in json.loads((dest.parent/'layout.json').read_text()) if str(r['kib'])==mode)
        with TemporaryDirectory() as tmp:
            generate(kit,dest,row,Path(tmp))
