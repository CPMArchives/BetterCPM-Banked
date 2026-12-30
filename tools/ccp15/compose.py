"""Compose single-profile driver media on disposable copies."""
from pathlib import Path
import subprocess,os,struct
from binascii import crc_hqx
import sys
from tempfile import TemporaryDirectory
from banked_ccp_media import START, SLOT
from build_banked_commands import package
from check_banked_calls import assemble
from check_banked_cpx import DISKDEFS, SIZE
from integrate import link

def compose(profile, output, rc, low):
    direct = os.environ.get('BCPM_DIRECT')=='1'
    config=(profile/'tree/src/bios/config.mac').read_text()
    if ('BCX_UNLOAD: CALL 03993H' in config) != direct:
        raise ValueError('Incompatible state service and host')
    if direct and 'CALL    03A80H' not in config:
        raise ValueError('Host requires pending profile support')
    if direct:
        if 'CALL    023ADH' not in config:
            raise ValueError('Exchange host requires matched mutation checks')
        overlay=(profile/'tree/src/banked/cpx-overlay.mac').read_text()
        if 'CALL COMMIT' not in overlay or 'SET 7,(HL)' not in overlay:
            raise ValueError('Unmatched profile transaction overlay')
        manager=(profile/'tree/build/utilities/cpx.lst').read_text(encoding='latin1')
        if 'SWAPREQ:' not in manager or 'EXIST:  LD HL,QUERY+4' not in manager:
            raise ValueError('Exchange manager preflight missing')
    output.mkdir(parents=True)
    src=(profile/'tree/ccp.expanded.mac').read_text()
    with TemporaryDirectory() as tmp:
        w=Path(tmp)
        old,labels=assemble(w,'z80asm','original',src,0x1e00)
        name='B2LO.SYS' if low else 'B2HI.SYS'
        slot,segment=link(w,old,labels,src,rc,low,name,True)
        (w/'diskdefs').write_text(DISKDEFS)
        (w/name).write_bytes(segment)
        for image in [profile/'complete.img',*sorted((profile/'providers').glob('*.img'))]:
            data=bytearray(image.read_bytes())
            assert len(data)==SIZE and data[START:START+SLOT]==package(old)
            data[START:START+SLOT]=slot
            (w/'disk').write_bytes(data)
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk',name,'0:'+name],cwd=w,check=True)
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk',name,'0:'+name[:4]+'.BAK'],cwd=w,check=True)
            if os.environ.get('BCPM_DIRECT')=='1':
                code,_=assemble(w,'z80asm','mini',Path(__file__).with_name('mini.mac').read_text(),0x298a)
                assert len(code)==126
                (w/'MINI.CCP').write_bytes(code+struct.pack('>H',crc_hqx(code,65535)))
                subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk','MINI.CCP','0:MINI.CCP'],cwd=w,check=True)
            (output/image.name).write_bytes((w/'disk').read_bytes())

if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions required')
    root,out=map(Path,sys.argv[1:])
    for mode in ('base','tc','plain'):
        for machine in ('cpmsim','romwbw'):
            for k in ([63] if mode!='base' else [63,62]):
                name=f'{machine}-{k}'
                compose(root/(mode+'-out')/name,out/mode/name,machine=='romwbw',k==62)
