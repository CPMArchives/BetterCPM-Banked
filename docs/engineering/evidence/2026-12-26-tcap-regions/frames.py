"""Check archived renderer bytes and export a static terminal view."""
from pathlib import Path
import base64
import html
import xml.etree.ElementTree as ET
import sys
import tempfile
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[3]/'tools/tcap'))
from replay import replay

# Draw the strokes to the exact cell edges even in fonts with line spacing.
ARMS = ('','LR','UD','RD','LD','RU','LU','LRD','UDR')
def stroke(code):
    ends = dict(L='H-6',R='H6',U='V-12',D='V12')
    return ''.join('M0 0'+ends[d] for d in ARMS[code])

def view(cells):
    background,ink = '#0e1e16','#a5cf9d'
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1008" height="624" viewBox="0 0 1008 624">',
             '<title>TDEMO on Banked, Tools menu with System information</title>',
             f'<rect width="1008" height="624" fill="{background}"/>',
             '<g font-family="Menlo, Consolas, monospace" font-size="20" xml:space="preserve">']
    for y in range(24):
        row = cells[y*80:y*80+80]
        i = 0
        while i<80:
            reverse = row[i]&128
            j = i+1
            while j<80 and row[j]&128==reverse:
                j+=1
            x,top,width = 24+i*12,24+y*24,(j-i)*12
            if reverse:
                parts.append(f'<rect x="{x}" y="{top}" width="{width}" height="24" fill="{ink}"/>')
            # Some SVG readers discard padded spaces before applying textLength.
            # Anchor each visible glyph to its own terminal cell.
            color = background if reverse else ink
            for column in range(i,j):
                char = chr(row[column]&127)
                if ord(char)<9:
                    code = ord(char)
                    parts.append(f'<path transform="translate({30+column*12} {top+12})" d="{stroke(code)}" stroke="{color}" stroke-width="2" fill="none"/>')
                elif char != ' ':
                    left = 24+column*12
                    parts.append(f'<text x="{left}" y="{top+19}" fill="{color}">{html.escape(char)}</text>')
            i = j
    return '\n'.join(parts+['</g></svg>',''])

def check_grid(svg,cells):
    """Check what survives SVG whitespace normalization, including inverse spaces."""
    screen = bytearray(b' '*1920)
    for item in ET.fromstring(svg).iter():
        if item.tag.endswith('rect') and item.get('fill')=='#a5cf9d':
            start = (int(item.get('y'))-24)//24*80+(int(item.get('x'))-24)//12
            for pos in range(start,start+int(item.get('width'))//12):
                screen[pos] |= 128
        elif item.tag.endswith('path'):
            x,y = map(int,item.get('transform')[10:-1].split())
            assert (x-30)%12==(y-36)%24==0 and item.get('stroke')=='#a5cf9d'
            pos = (y-36)//24*80+(x-30)//12
            assert screen[pos]==32
            screen[pos] = next(i for i in range(1,9) if stroke(i)==item.get('d'))
        elif item.tag.endswith('text'):
            assert len(item.text.strip())==1 and 'textLength' not in item.attrib
            x,y = int(item.get('x'))-24,int(item.get('y'))-43
            assert x%12==y%24==0 and 0<=x<960 and 0<=y<576
            pos = y//24*80+x//12
            assert item.get('fill')==('#0e1e16' if screen[pos]&128 else '#a5cf9d')
            assert screen[pos] & 127 == 32
            screen[pos] = (screen[pos] & 128) | ord(item.text)
    assert screen==cells, [(i,a,b) for i,(a,b) in enumerate(zip(screen,cells)) if a!=b][:6]

if not __debug__:
    raise SystemExit('Use assertions')
reference = None
for target in ('cp','r'):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        rows = dict(line.split() for line in (HERE/(target+'-frames.txt')).read_text().splitlines())
        for mode in ('dec','ansi','vt52'):
            for action in ('desk','menu','help','back','restore'):
                name = mode+'-'+action+'.bin'
                (folder/name).write_bytes(zlib.decompress(base64.b64decode(rows[name],validate=True)))
            frames = {}
            text = replay(folder,mode,frames)
            check_grid(view(frames['help'][0]),frames['help'][0])
            if reference is None:
                reference = text
                preview = view(frames['help'][0])
            assert reference==text
if len(sys.argv)==1:
    assert (HERE/'help.svg').read_text()==preview, 'Regenerate the checked-in preview'
if len(sys.argv)==2:
    Path(sys.argv[1]).write_text(preview)
print('PASS both captured displays, all three profiles, all frames')
