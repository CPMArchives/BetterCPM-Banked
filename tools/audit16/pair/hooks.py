"""Use the same observer with a directed exit to each real consuming hook."""
import json,sys
from concurrent.futures import ThreadPoolExecutor
from marker import execute, row
s=row['symbols']
targets=[s['NOTICE'],0x4866,0x4875,0x20ca,s['CANCELQ'],s['OWN'],s['PUBLISH'],s['RAW']]
if __name__=='__main__':
    cases=[('4c67',tail,f'{addr:04x}',7,6,value)
           for addr in targets for value in (0,16,19) for tail in (True,False)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for record in pool.map(execute,cases):
            print(json.dumps(record),flush=True)
