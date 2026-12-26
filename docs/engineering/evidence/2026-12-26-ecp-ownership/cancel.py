"""Exercise a pending typed sibling after refusal on a separate image."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
mode=sys.argv[1]
source=Path('trial.py').read_text()
start=source.index("    test('ping','03")
end=source.index('finally:',start)
reason='ECP budget' if mode=='explicit' else 'Limit'
chain="submit r1" if mode=="explicit" else "legacy l1"
notice="Script depth" if mode=="explicit" else "Limit"
source=source[:start]+f"""    test('submit many;echo SIBLING','{reason}',count=3)
    test('ping','03RESOLVER>ping','OK',count=1)
    test('{chain};echo AFTER','{notice}')
    test('ping','03RESOLVER>ping','OK',count=1)
    assert b'PASTLIMIT' not in t.data
    print('PASS',flush=True)
"""+source[end:]
source=source.replace("else '.txt'","else '.cancel'")
sys.argv=['trial.py',sys.argv[2],'63']
exec(compile(source,'trial.py','exec'))
