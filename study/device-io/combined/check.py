"""Check combined outputs or a saved log packet. Assertions are mandatory."""
from pathlib import Path
import hashlib
import json
import sys

if not __debug__:
    raise SystemExit('Run without -O')
root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'results'
saved = (root/'images.sha256').exists()
if saved:
    hashes = {p:h for h,p in (s.split() for s in (root/'images.sha256').read_text().splitlines())}

def digest(path):
    if saved:
        return hashes[path.as_posix()]
    return hashlib.sha256((root/path).read_bytes()).hexdigest()

def verify(mode, machine, size):
    rc = machine=='romwbw'
    name = f'{machine}-{size}'
    base = Path(mode+'-out')/name
    logs = root/mode/'logs'
    system = digest(base/'complete.img')
    extra = ['sio','cancel','irq'] if rc else ['port','1A','1R','2A','2R','3R']
    expected = ['core','pending','recovery','queue','boundary','assoc','3A','disk1']+extra
    if mode=='tc':
        expected.append('display')
    if mode=='base' and size==63:
        expected.append('cache')
    results = {}
    for case in expected:
        text = (logs/f'{name}-{case}.txt').read_text()
        assert 'Traceback' not in text and 'AssertionError' not in text, (name,case)
        results[case] = text
        if case=='assoc' or case[0].isdigit():
            assert text.endswith('COMPLETE\n')
            if case=='assoc':
                for marker in ['HERE=B7 TARGET SAVED','TARGET-HELLO','Pop 1','Association saved']:
                    assert marker in text,marker
            else:
                assert 'CHILDBEGIN-RETRY' in text
        elif case in ['port','sio','irq','cancel']:
            provider = 'sio.img' if case in ['sio','cancel'] else 'drivers.img'
            assert text.startswith('system '+system+'\nimage '+digest(base/'providers'/provider)+' ')
            if size==63:
                assert ('resident 506 slot 512' if rc else 'resident 512 slot 512') in text
            if case=='cancel':
                assert "AFTER THREE RETRIES S b'Aa'" in text
                assert "AFTER THREE RETRIES R b'AaZ'" in text and text.endswith('CANCELLATION VERIFIED\n')
            else:
                assert text.endswith('DRIVERS VERIFIED\n')
                if case!='irq':assert 'EXACT OUTPUT VERIFIED' in text
                if rc:assert 'CTC RESULT '+case in text
        else:
            assert text.startswith(f'image {system} common {size*1024+256}\n')
            if case=='cache':
                assert 'CACHE HANDOFF PASS' in text and text.endswith('CACHE VERIFIED\n')
                adapters=[line.split() for line in text.splitlines() if line.startswith('adapter ')]
                assert len(adapters)==(1 if rc else 2)
                if not saved:
                    targets=[base,Path('tc-out')/name]
                    if rc:targets.append(Path('base-out/romwbw-62'))
                    for target in targets:
                        image=(root/target/'complete.img').read_bytes()
                        for (_,length,h),offset in zip(adapters,[4096,1024]):
                            assert hashlib.sha256(image[offset:offset+int(length)]).hexdigest()==h
            elif case=='boundary':
                assert text.endswith('RAW BOUNDARIES VERIFIED\n')
                assert text.count("RAW b'")== (9 if rc else 7)
                if rc:
                    for code in ['53','52']:
                        assert f"PROMPT ORDER ['TX 4C', 'RX {code}', 'TX 49']" in text
            elif case=='display':
                for terminal in ['ANSI','VT52','DEC','Basic']:
                    assert text.count('OBSERVED '+terminal+' console')==2
                assert text.endswith('TERMINAL VERIFIED\n')
            elif case=='disk1':
                assert text.endswith('STORAGE VERIFIED\n')
                for j in range(2):
                    block=b''.join(hashlib.sha256(bytes([j,i])).digest()*4 for i in range(137))
                    for target in [f'src{j}.bin',f'out{j}.bin']+(['again.bin'] if j==0 else []):
                        assert f'VERIFIED {target} {len(block)} {hashlib.sha256(block).hexdigest()}' in text
            else:
                assert text.endswith('MEDIA VERIFIED\n')
    for case in ('core','disk1'):
        s=results[case]
        assert 'SEVEN ADMISSIONS VERIFIED' in s
        assert ('PASS 64512 through FCFFh' if size==63 else '62 KiB COM passed') in s
        if size==63:assert ('244,992 bytes' if rc else '122,240 bytes') in s
    for marker in ['PENDING RESOLVED','PERMANENT PENDING OWNERSHIP VERIFIED','RAW RETRY SKIP AND TYPEAHEAD VERIFIED']:
        assert marker in results['pending']
    assert 'Wire receipts 214 credits 200' in results['recovery'] and 'ORDER OK 200 bytes' in results['recovery']
    assert 'BUSY VERIFIED, 16 attempts, no accepted byte' in results['queue']
    assert 'QUEUE FULL SKIP VERIFIED' in results['queue']
    manifest=root/base/'new.json'
    if saved:
        assert hashlib.sha256(manifest.read_bytes()).hexdigest()==digest(base/'new.json')
    if manifest.is_file():
        meta=json.loads(manifest.read_text())
        parts=meta['components']
        assert meta['common']==size*1024+256
        assert (size==63)==('mms-fixed' in parts)
        assert {'ecp-reply','ecp-watch','assoc-decode','shell-overlay','driver-register','menu'}<=parts.keys()
        for key,address in [('fifo',0x1077),('budget',0xfed),('menu',0xe00),('gateway',0x17c0),
                            ('control',0x1898),('ecp-reply',0x4b80),('assoc-decode',0x1798)]:
            assert parts[key]['address']==address,key
    if not saved:
        assert (root/mode/'check'/(name+'-build')/'disk.img').resolve()==(root/base/'complete.img').resolve()
    print(mode,name,len(expected),'boots verified')
    return len(expected)

if __name__=='__main__':
    total=0
    for mode in ('base','tc'):
        for machine in ('cpmsim','romwbw'):
            for size in ([62,63] if mode=='base' else [63]):
                total+=verify(mode,machine,size)
    print(total,'boots verified')
