import json
from pathlib import Path
symbols=json.loads(Path('links.jsonl').read_text().splitlines()[0])['symbols']
code=Path('observe.inc').read_text().replace('BANKZERO','memory[0]').replace('ACC','A')
for key in ['BEFORE','AFTER','STOP','REUSER']:
    code=code.replace(key+'_PC',str(symbols['STOPQ' if key=='STOP' else key]))
print('''#include <stdio.h>
#include <stdlib.h>
static void bc_after(void){}
static void bc_before(void){
    unsigned b0=!selbnk,pos=PC,count=256*B+C;
'''+code+'}')
