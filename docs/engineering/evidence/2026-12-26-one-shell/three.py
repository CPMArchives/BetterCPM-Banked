"""Generate the three-level control in a fresh copy of the trial sources."""
from pathlib import Path
def rewrite(file,old,new):
    p=Path(file)
    text=p.read_text()
    assert text.count(old)==1,old
    p.write_text(text.replace(old,new))
rewrite('one.mac','CP 5\n','CP 4\n')
rewrite('one.mac','CP 4\n        JR NC,BAD','CP 3\n        JR NC,BAD')
rewrite('one.mac','INDEX:  LD A,2','INDEX:  LD A,16')
p=Path('one.mac')
p.write_text(p.read_text().split('; Every eighth')[0]+"""PACK:   ADD A,128
        LD L,A
        LD A,D
        OR A
        JR Z,PLAIN
        LD (HL),E
PLAIN:  LD L,(HL)
        RET
        END
""")
rewrite('hook.mac','CP 4\n','CP 3\n')
rewrite('build.py',"('VIEW','VIEW',3,'A0:TOOLS'),('TOOLS','TOOLS',4,","('VIEW','VIEW',3,")
rewrite('build.py',"('TOOLS62','TOOLS',4,","('VIEW62','VIEW',3,")
p=Path('build.py')
p.write_text(p.read_text().replace('depth==4','depth==3'))
rewrite('run.py',"'VIEW.COM','TOOLS.COM'","'VIEW.COM'")
rewrite('run.py',"'TOOLS62.COM' if name=='TOOLS.COM'","'VIEW62.COM' if name=='VIEW.COM'")
rewrite('run.py',"'VIEW SAVED 3 LINE 8','COPY REFUSED','TOOLS SAVED 4 LINE 125'","'COPY REFUSED','VIEW SAVED 3 LINE 125'")
rewrite('run.py',"'TOOLS VERIFIED 36 POP 3',","")
rewrite('run.py',"b'TOOLS VERIFIED'","b'VIEW VERIFIED'")
rewrite('run.py','==21','==16')
