from pathlib import Path
import struct
from check_banked_calls import assemble
def extra(build, maximum, active, api):
 # An SDK client with a conventional fallback and a no-mapping release probe.
 s="""        CALL MMS_DISCOVER
        OR A
        JR NZ,FALL
        LD DE,NEED
        CALL MMS_CALL
        OR A
        JR Z,GRANTED
        CP 9
        JP NZ,BAD
FALL:   LD HL,1234H
        LD (BUFFER),HL
        LD HL,(BUFFER)
        LD DE,1234H
        OR A
        SBC HL,DE
        JR NZ,BAD
        LD DE,LOCAL
        JR SHOW
GRANTED:LD DE,CLEAR
        CALL MMS_CALL
        OR A
        JR NZ,BAD
        LD DE,LARGE
        JR SHOW
BAD:    LD DE,FAIL
SHOW:   LD C,9
        CALL 5
        JP 0
BUFFER: DW 0
NEED:   DB 10,0,0,0,1,0,0,0,0,0
CLEAR:  DB 2,11
LOCAL:  DB 'Local fallback passed$'
LARGE:  DB '64K granted$'
FAIL:   DB 'Fallback failed$'
"""
 build('fallback',s+api+'\n')
 if not active:return
 # Make three holes between live objects, require a multi-extent allocation.
 s='';blocks=''
 def call(name,op,length,sz=0,from_=None,status=0):
  nonlocal s,blocks
  blocks+=name+': DB '+','.join(map(str,bytes([length,op])+struct.pack('<I',sz)+bytes(length-6)))+'\n'
  if from_:s+=f'        LD HL,{from_}+6\n        LD DE,{name}+2\n        LD BC,4\n        LDIR\n'
  s+=f'        LD DE,{name}\n        LD C,190\n        CALL 5\n        CP {status}\n        JP NZ,BAD\n'
 for i in range(6):call('OBJ'+str(i),0,10,2048)
 for i in (0,2,4):call('DEL'+str(i),1,6,from_='OBJ'+str(i))
 call('LIMIT',12,6)
 s+='''        LD HL,(LIMIT+2)
        LD DE,(LIMIT+4)
        LD (HUGE+2),HL
        LD (HUGE+4),DE
'''
 call('HUGE',0,10)
 call('LEFT',12,6)
 for i in (1,3,5):call('LIVE'+str(i),6,15,from_='OBJ'+str(i))
 s+='''        LD DE,CLEAR
        LD C,190
        CALL 5
        OR A
        JP NZ,BAD
'''
 call('REST',12,6)
 s+=f'''        LD HL,(REST+2)
        LD DE,{maximum%65536}
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD HL,(REST+4)
        LD DE,{maximum//65536}
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD HL,LIMIT+2
        LD B,4
        CALL DUMP
        LD HL,LEFT+2
        LD B,4
        CALL DUMP
        LD DE,GOOD
        JR SHOW
BAD:    LD DE,FAIL
SHOW:   LD C,9
        CALL 5
        JP 0
CLEAR:  DB 2,11
GOOD:   DB 'Fragment reuse passed$'
FAIL:   DB 'Fragment reuse failed$'
'''
 build('frag',s+blocks)
