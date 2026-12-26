from pathlib import Path
import sys
root=Path(__file__).resolve().parent
parent=root.parent/'mmsbuffers'
s=(parent/'build.py').read_text()
for file in ['user.mac','packet.mac']:
 s=s.replace("root/'"+file+"'", "parent/'"+file+"'")
exec(compile(s,str(parent/'build.py'),'exec'))
