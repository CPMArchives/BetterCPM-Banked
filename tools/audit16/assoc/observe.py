"""Build disposable observers without modifying guest memory."""
import sys
from pathlib import Path
import probe
src,out=map(lambda s:Path(s).resolve(),sys.argv[1:3])
rc=len(sys.argv)>3
out.mkdir(exist_ok=True)
probe.body+=r"""
if (b0 && (pos==0x4c18 || pos==0x4903 || pos==0x1c03 || pos==0x1d05 || pos==0x1c06 || pos==0x1d51 || pos==0x1d0b)){
 unsigned char *bank=MEMORY;
 if(bank[0x4bf3]==1 || bank[0x4bf3]==2){
  FILE *a=fopen("seen","a");
  fprintf(a,"%04x %02x ",pos,bank[0x4bf3]);
  for(unsigned j=0x1cff;j<=0x1d0e;j++)fprintf(a,"%02x",bank[j]);
  fprintf(a," %02x%02x%02x %02x%02x%02x\n",bank[0x1d20],bank[0x1d21],bank[0x1d22],bank[0x1d51],bank[0x1d52],bank[0x1d53]);
  fclose(a);
 }
}
""".replace('MEMORY','(ramrom+(50<<14))' if rc else 'memory[0]')
print(probe.build(rc,src,out))
