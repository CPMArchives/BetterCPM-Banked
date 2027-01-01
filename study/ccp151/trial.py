"""Prepare isolated copies of 1.5 tools for a reader retirement experiment."""
from pathlib import Path
import sys
import shutil

if not __debug__:
    raise SystemExit("Assertions required")
out = Path(sys.argv[1])
shutil.copytree(Path("tools/ccp15"), out)
p = out / "integrate.py"
s = p.read_text()
s = s.replace("        used[0].append((0x298a,0x2a8a))\n", "")
s = s[:s.index("        runs.remove((0x288a")] + s[s.index("    table = ''"):]
s = s[:s.index("        loop=loop.replace(call(0x1eb0)")] + r"""        loop=loop.replace('EXT:\n', 'EXT:\n        CALL 04D00H\n        JP C,TOP\n')
""" + s[s.index("    if fast:",s.index("        loop=loop.replace(call(0x1eb0)")):]
assert '0x288d' not in s and '0x298a' not in s and 'installer' not in s
p.write_text(s)
p = out / "compose.py"
s = p.read_text()
p.write_text(s[:s.index("            if os.environ.get('BCPM_DIRECT')")] + s[s.index("            (output/image.name)") :])
p = out / "direct.py"
s = p.read_text()
a = s.index("            if os.getenv('CCP_BOUNDARY')",s.index("            check('cpx list','RCP.CPX')"))
b = s.index("            check('rsx all.rsg','RSX updated')",s.index("                print('LIMIT PASS'"))
s = s[:a] + """            check('b2stat','+')
            check('var keep=Original')
            for name in ('mini','default','bad','missing'):
                check('ccp '+name,'?')
            check('show test','?')
            check('echo %KEEP%','Original')
            check('epush')
            check('var keep=Temporary')
            check('epop')
            check('echo %KEEP%','Original')
            check('push')
            check('pop')
            check('over','FILE WILL NOT FIT')
""" + s[b:]
s = s.replace("        put('BAD.CCP',bytes(128))", """        # A stale, correctly formed MINI file must not activate the former hook.
        mini,_=assemble(w,'z80asm','mini',Path(__file__).with_name('mini.mac').read_text(),0x298a)
        put('MINI.CCP',mini+struct.pack('>H',crc_hqx(mini,65535)))
        put('BAD.CCP',bytes(128))""")
s = '\n'.join(line for line in s.split('\n') if "check('ccp " not in line or "+name" in line)
s = s.replace("check('show %", "check('echo %").replace("check('show test','test')","check('b2stat','-')")
s = s.replace("            print('PASS',mode", "            check('b2stat','+')\n            print('PASS',mode")
p.write_text(s)

# Retain the release selector probe with a negative command check.
s = Path("tools/ccp15/direct.py").read_text()
a = s.index("                check('var keep=Dual')")
b = s.index("                print('DUAL PASS'",a)
dual = (s[a:b].replace("'CCP active'", "'?'").replace("'Default CCP'", "'?'")
        .replace("check('show %KEEP%'", "check('echo %KEEP%'"))
(out/'selector.py').write_text(s[:a] + dual + s[b:])

# Log actual assembler writes separately from reserved upper bounds.
for folder in (out, out.parent / 'measured'):
    if folder != out:
        shutil.copytree(Path("tools/ccp15"),folder)
    path = folder/'integrate.py'
    s = path.read_text()
    mark = "        used[bank].append"
    assert s.count(mark) == 1
    path.write_text(s.replace(mark, """        if addr in (0x2493,0x288a,0x3200,0x20dc): print("SIZE",hex(addr),len(data),hex(stop))
""" + mark))
