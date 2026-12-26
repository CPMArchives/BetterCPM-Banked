from pathlib import Path
import os
reply={'B':28,'C':32}[os.environ['INFO']]
src=Path('../../mmsformat/build.py').read_text()
assert src.count('([],18,27)')==1
exec(src.replace('([],18,27)',f'([],18,{reply})'))
