from pathlib import Path
import sys,subprocess,os,shutil
base=Path(sys.argv[1]).resolve()
n=int(sys.argv[2])
assert n in (3,4)
for item in ('source','cpmsim-63-build','romwbw-63-build'):
    Path(item).symlink_to(base/item)
Path('repo').symlink_to(base/'source')
for name in ['aware.com','stock.com','probe.mac','on.mac','off.mac','dma.mac']:
    shutil.copyfile(base/name,name)
shutil.copytree(base/'shell','shell',ignore=shutil.ignore_patterns('*.RSX'))
def edit(p,a,b):
    f=Path(p)
    s=f.read_text()
    assert s.count(a)==1,a
    f.write_text(s.replace(a,b))
edit('probe.mac','        LD DE,ONE',"""        LD DE,START
        CP 'J'
        JP Z,SEND
        LD DE,ONE""")
edit('probe.mac','ONE:    DB',"START:  DB 4,'MENU'\nONE:    DB")
if n==3:
    edit('shell/one.mac','        CP 5\n','        CP 4\n')
    edit('shell/one.mac','        CP 4\n        JR NC,BAD','        CP 3\n        JR NC,BAD')
    edit('shell/build.py',"('VIEW','VIEW',3,'A0:TOOLS')","('VIEW','VIEW',3,'runmax;fprobe;ping;ECHO ')")
    p=Path('shell/build.py')
    p.write_text(p.read_text().replace('depth==4','depth==3'))
else:
    edit('shell/build.py',"'runmax;ECHO '","'runmax;fprobe;ping;ECHO '")
# Read the active context on each return, before verifying frame bytes.
edit('shell/build.py',"""    emit('JP 0','RESUME:')""","""    emit('JP 0','RESUME:','LD DE,2','LD C,238','CALL 5','LD A,H','CP 1','JP NZ,FAIL',
         'LD A,L','AND 15','ADD A,48','LD E,A','LD C,2','CALL 5')""")
os.environ['SHELL_LAB']=str(Path.cwd())
subprocess.run([sys.executable,'-B','build.py'],cwd='shell',check=True,stdout=subprocess.DEVNULL)
h=Path('shell/hook.mac').read_text()
# Three independent assembly units. Resolve local calls across the gaps.
s=h[h.index('        JR NC,NO_TYPED'):h.index('EDIT:   CALL')]
s=s.replace('        CALL 0484FH','        CALL 04EF4H').replace('        JP Z,0248DH','''        JR NZ,EDIT
        LD A,1
        LD (048FCH),A
        JP 0248DH''').replace('        JR EDIT\nDROP:', 'DROP:')
s=s.replace('JR C,EDIT','JP C,EDIT').replace('JR NZ,EDIT','JP NZ,EDIT').replace('JR Z,EDIT','JP Z,EDIT').replace('JR NC,EDIT','JP NC,EDIT').replace('JR EDIT','JP EDIT')
s=s.replace('01D01H','03CF7H').replace('01D02H','03CF8H')
def asm(name,addr,src):
    Path(name+'.mac').write_text(f'        ASEG\n        ORG {addr}\n'+src+'        END\n')
    subprocess.run(['z80asm','-fb','-o'+name+'.bin','-l'+name+'.lst',name+'.mac'],check=True)
    print(name,len(Path(name+'.bin').read_bytes()))
asm('lookup',0x500,h[h.index('LOOK:'):h.index('LINE:')]+h[h.index('PREFIX:'):h.index('        END')]+'''EDIT:   XOR A
        LD (048FCH),A
        CALL 04840H
        CALL 02490H
        JP 01F6FH
''')
asm('copy',0x4ec4,'GET EQU 0526H\n'+h[h.index('COPY:'):h.index('LOOK:')]+h[h.index('LINE:'):h.index('PREFIX:')]+'''        LD A,(048FCH)
        OR A
        JP Z,0484FH
        JP 04846H
''')
asm('acquire',0x580,'''LOOK EQU 0500H
GET EQU 0526H
PREFIX EQU 052FH
LINE EQU 04EE0H
EDIT EQU 0533H
COPY EQU 04EC4H
'''+s)
