from check_banked_hbios_62k import ide_header
from pathlib import Path
for suffix in ('','-MMS'):
 data=Path('kit/BetterCPM-Banked-1.4-Standalone'+suffix+'/Banked-Boot.img').read_bytes()
 dest=Path('rc'+suffix+'.ide')
 with dest.open('xb') as output:
  output.write(ide_header(data[:260*4*16*512],16))
  output.write(data)
