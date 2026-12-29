"""Verify replayable evidence without a running emulator."""
from pathlib import Path
import zlib,base64,tempfile,hashlib
from replay import replay

def unpack(s):return zlib.decompress(base64.b64decode(s,validate=True))
def audit():
    e=Path('evidence')
    ref={}
    with tempfile.TemporaryDirectory() as tmp:
        for p in ['cpmsim','romwbw']:
            folder=Path(tmp)/p
            folder.mkdir()
            for line in (e/(p+'-frames.txt')).read_text().splitlines():
                name,compressed=line.split()
                assert Path(name).name==name
                (folder/name).write_bytes(unpack(compressed))
            for mode in ['ansi','dec','vt52']:
                frames={}
                replay(folder,mode,frames)
                assert ref.setdefault(mode,frames)==frames
        # Reuse the repository's checked character-cell exporter.
        tool=Path('../../docs/engineering/evidence/2026-12-26-tcap-regions/frames.py')
        env={'__file__':str(tool.resolve())}
        exec(tool.read_text().split('if not __debug__:')[0],env)
        cells=ref['dec']['keys'][0]
        svg=env['view'](cells).replace('TDEMO on Banked, Tools menu with System information','KBD /SHOW on Banked, Dvorak with a macro assigned to j')
        env['check_grid'](svg,cells)
        if __name__=='__main__':assert (e/'dvorak.svg').read_text()==svg
        else:(e/'dvorak.svg').write_text(svg)
    for line in (e/'sessions.txt').read_text().splitlines():
        name,digest,data=line.split()
        raw=unpack(data)
        assert hashlib.sha256(raw).hexdigest()==digest
        if name.endswith('-guard'):
            assert raw.count(b'62 KiB COM passed' if '-62-' in name else b'PASS 64512 through FCFFh')==3
            assert b'VERX' in raw and b'FROM BATCH' in raw and b'BAD STATUS' not in raw
    print('Both renderers match across all 1920 cells in each frame. Transcript checks passed.')
if __name__=='__main__':audit()
