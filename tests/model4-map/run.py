"""Run from project root. Use an empty output folder and disposable media."""
from pathlib import Path
import sys, shutil, hashlib, subprocess, json, argparse
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'tools'))
from build_trs80_boot import assemble,SOURCE
from build_montezuma_extended_790k import build,verify,RAW_SIZE
from add_cpm_file_to_dmk import extract_raw

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--emu',type=Path)
    opt=parser.parse_args()
    out=opt.out.resolve()
    out.mkdir(parents=True)
    asm=Path(shutil.which('z80asm'))
    boot=assemble(asm,SOURCE/'boot.mac',out/'boot.bin',0x4300)
    print('boot',len(boot),digest(boot))
    fixed=(here.parents[1]/'src/banked/mms/fixed.mac').read_text()
    # Bank 2 system, bank 3 trial metadata, HyperMEM pair zero.
    for old,new in [('        NOP\n        NOP\n',''),('PORTM EQU 21','PORTM EQU 132'),('HOME EQU 0','HOME EQU 103'),
                    ('META EQU 15','META EQU 119'),('        CPL\n\n        LD C,A','        CPL\n        AND 127\n        LD C,A')]:
        assert fixed.count(old)==1
        fixed=fixed.replace(old,new)
    # Limit transfer runs to a 32K window. Reclaim two NOPs in ALLOC
    # Keep DISCOVER and LIMIT fixed. Recheck all installer patches before integration.
    (out/'kernel.mac').write_text(fixed)
    kernel=assemble(asm,out/'kernel.mac',out/'kernel.bin',0x5600)
    assert len(kernel)==512 and kernel[0x1d7:0x1d9]==bytes([254,180])
    mover=kernel[0x30:0x3f]
    assert mover.hex()=='d384edb01804d384edb83e67d384c9'
    print('fixed',len(kernel),digest(kernel))
    results=[]
    for mem,count in [('128',3),('hyper:1024',31)]:
        for negative in [False,True]:
            folder=out/(mem.replace(':','-')+('-duplicate' if negative else ''))
            folder.mkdir()
            src=folder/'map.mac'
            src.write_text(f'COUNT EQU {count}\nMASK EQU {30 if negative else 31}\n'+(here/'probe.mac').read_text().replace('@mover@',','.join(map(str,mover))))
            code=assemble(asm,src,folder/'map.bin',0x9000)
            raw=bytearray([229])*RAW_SIZE
            raw[:len(boot)]=boot
            raw[512:512+len(code)]=code
            image=build(raw)
            verify(image,require_blank=False)
            assert extract_raw(image)==raw
            (folder/'map.dmk').write_bytes(image)
            expected='MAP FAIL' if negative else 'MAP PASS'
            args=['-m4','-mem',mem,'-batch','-turbo','-d0','map.dmk','-itime','12000','-iw',expected,'-it','-ix']
            item=dict(case=folder.name,bytes=len(code),sha256=digest(image),args=args,status='built')
            results.append(item)
            print(item,flush=True)
            if opt.emu:
                try:
                    p=subprocess.run([str(opt.emu.resolve()),*args],cwd=folder,timeout=40,capture_output=True)
                    (folder/'process.log').write_bytes(p.stdout+p.stderr)
                    item['exit']=p.returncode
                    screens=list(folder.glob('trs80-text-*.bin'))
                    item['status']='pass' if p.returncode==0 and any(expected.encode() in f.read_bytes() for f in screens) else 'unconfirmed'
                except subprocess.TimeoutExpired:
                    item['status']='timeout'
            (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    if opt.emu and any(r['status']!='pass' for r in results):
        sys.exit(1)

if __name__=='__main__':
    main()
