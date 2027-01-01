"""Exercise the actual link with deliberately invalid inputs, without modifying files."""
import os,sys
from pathlib import Path
from tempfile import TemporaryDirectory
import integrate,envlink
if not __debug__: raise SystemExit('Assertions required')
os.environ['BCPM_DIRECT']='1'
root=Path(sys.argv[1])
for platform in ('cpmsim','romwbw'):
 tree=root/'profiles/base-out'/(platform+'-63')/'tree'
 source=(tree/'ccp.expanded.mac').read_text()
 with TemporaryDirectory() as td:
  work=Path(td)
  old,symbols=integrate.assemble(work,'z80asm','original',source,0x1e00)
  original=envlink.body
  def link():
   return integrate.link(work,old,symbols,source,platform=='romwbw',False,'B2HI.SYS',True)
  reference=link()
  for name in ('dispatch','history','locations','arguments','expand','classify'):
   def bad(*names):
    text=original(*names)
    return text+'        LD HL,(v_owner)\n' if name in names else text
   envlink.body=bad
   try:
    link()
   except ValueError as exc:
    assert 'Private variable layout' in str(exc)
   else:
    raise AssertionError(name)
   finally:
    envlink.body=original
   print(platform,name,'private access rejected')
  before=envlink.RAM['V_EXPBUF']
  for address in (0x3990,0x4000):
   envlink.RAM['V_EXPBUF']=(address,128)
   try:
    link()
   except AssertionError:
    assert address==0x3990
   except ValueError as exc:
    assert address==0x4000 and 'Bank 2 overlap' in str(exc)
   else:
    raise AssertionError('overlap accepted')
   finally:
    envlink.RAM['V_EXPBUF']=before
   print(platform,hex(address),'overlap rejected')
  envlink.RAM['V_EXPBUF']=(0x4eb0,128)
  host,remote=link()
  envlink.RAM['V_EXPBUF']=before
  # The host embeds the segment CRC. The dispatcher must not embed scratch addresses.
  assert remote!=reference[1] and remote[:256]==reference[1][:256]
  assert link()==reference
  print(platform,'scratch relocation preserved dispatcher, original link reproduced')
