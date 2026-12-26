from pathlib import Path
import sys
s=Path('run.py').read_text().replace("for key,lines in [","for key,lines in [('nest',['JNEST']),('spent',['PING','JNEST']),")
a=s.index("    test('jnest'")
b=s.index("    test('ping','03",a)
s=s[:a]+"""    def trace(cmd):
        print(cmd,flush=True)
        t.type_command(cmd)
        t.expect(PROMPT,360 if rc else 20)
    trace('submit nest')
    trace('empty')
    trace('submit spent')
    trace('empty')
    trace('jnest;echo TYPED')
    trace('empty')
    trace('rsx unload xone')
    trace('ping')
    trace('stat mem')
"""+s[s.index('finally:'):]
exec(compile(s.replace("else '.txt'","else '.boundary'"),'edges','exec'))
