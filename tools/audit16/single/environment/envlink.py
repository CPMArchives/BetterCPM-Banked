"""Private command environment. Sections are Z80 sources, never edited by the linker."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent
STORE=re.compile(r'\b(?:H_)?V_(?:HEAD|OWNER|FIRST|END|KLEN|KEY|SLOT|PREFIX|SUFFIX|TAIL|USED|FOUND|VALUE|NEXT|CUR|PREV)\b')
def body(*names):
    return ''.join((ROOT/(name+'.inc')).read_text() for name in names)

def public_source(text):
    for line in text.splitlines():
        if STORE.search(line.split(';')[0].upper()):
            raise ValueError('Private variable layout referenced outside store: '+line.strip())
    return text

def take(labels,names):
    return {name:labels[name] for name in names.split()}

def host(labels,names):
    return {'H_'+k:v for k,v in take(labels,names).items()}

def link(asm,put,slot,segment,symbols,transport,rc):
    # Host owns the table and its validation. The plan and the commit share
    # six bytes only from successful preflight through the end of publication.
    assert symbols['V_READY']==0x360b and symbols['V_KIND']==0x391e
    assert symbols['V_PREFIX']==symbols['V_VALUE']+2
    assert symbols['V_SUFFIX']==symbols['V_VALUE']+4
    assert symbols['CCP_RAW']==symbols['CCP_DATA']+127
    assert symbols['V_ALIASES']==1
    assert symbols['CCP_COUNT']==RAM['LINE'][0]
    assert symbols['V_HEAD']==RAM['FIELDS'][0]
    assert symbols['V_KIND']==RAM['KIND_BYTE'][0]
    assert symbols['LY_PD2']==0x72f4
    def install(bank,tag,start,limit,text,imports):
        data,labels=asm(tag,start,text,imports)
        put(bank,start,data,limit)
        return labels

    install(slot,'owner',symbols['V_READY'],symbols['V_IDENT'],body('owner'),
            take(symbols,'BDOS LY_PD2 V_ALIASES V_ALIASOK V_CAP V_CMPKEY V_CUR V_END V_ERROR V_FIRST V_HEAD V_IDENT V_KEY V_MFATAL V_MRESET V_NAME V_NEXT V_OWNER V_PREV V_TEXT'))
    record=install(slot,'record',0x395c,0x3990,body('record'),
                   take(symbols,'V_KEY V_KLEN V_OWNER V_PREFIX V_SLOT V_SUFFIX V_VALUE'))
    move=install(slot,'splice',0x3860,0x38a0,body('splice'),
                 {**take(record,'INSREC PUBLISH'),'V_PREFIX':symbols['V_PREFIX']})
    lookup=install(slot,'lookup',0x38fc,0x391e,body('lookup'),take(symbols,'V_FIND V_IDENT V_TEXT'))

    # Physical fragments of one module. Its controller plans a bounded edit,
    # the host executes it. Only bridge and store get private host operations.
    imports=take(symbols,'CCP_COUNT CCP_DATA CCP_RAW V_ALIASES V_CAP V_DELETE V_END V_FIRST V_FOUND V_KLEN V_MFULL V_MINVALID V_MOFF V_MOVER V_MUNDEF V_OLEN V_OUT V_OWNER V_PREFIX V_SLOT V_SUFFIX V_TAIL V_TOKEN V_USED V_VALUE V_VLEN')
    imports.update(take(transport,'GET0 POLLIRQ PUT0 READAT SERVICE'))
    imports.update(host(symbols,'BDOS V_READY CCP_PSKIP V_ERROR VA_ERROR VA_INVALID V_INVALID V_PRINT V_SPECIAL V_IDENT V_FIND V_ADVANCE V_ALIASOK V_VISIBLE'))
    imports.update(host(move,'SPLICE'))
    imports.update(host(lookup,'LOOKUP0'))
    imports.update(V_EXPBUF=RAM['V_EXPBUF'][0],KIND_BYTE=RAM['KIND_BYTE'][0],ROMWBW=int(rc))
    code=public_source(body('expand','arguments'))+body('store','words','bridge','binding')
    env=install(segment,'variables',0x4000,0x4600,code,imports)
    classifier=install(segment,'classify',0x3b00,0x3b40,public_source(body('classify')),
                       {**take(env,'CCP_WORD V_KVAR V_KALIAS'),**take(imports,'CCP_COUNT GET0')})
    stacks=install(segment,'stacks',0x4d00,0x4eb0,
                   public_source(body('stack_commands'))+body('snapshots')+public_source(body('locations','stack_data')),
                   {**take(env,'BDOS CCP_WORD FRAME'),**take(transport,'READAT WRITEAT'),
                    **take(symbols,'V_OWNER V_END'),'FRAME1':RAM['FRAME1'][0],'FRAME2':RAM['FRAME2'][0]})
    shared=take(env,'BDOS CCP_WORD CCP_PSKIP')
    commands={**take(env,'V_COMMAND V_EXPAND EXPIN CHANGED'),**take(classifier,'CLASSIFY'),
              **take(stacks,'STACKS')}
    return shared,commands

def dispatch(asm,put,segment,symbols,transport,commands,shared,monitor,rc):
    # The dispatcher has no link access to the table, descriptors or commit.
    imports=host(symbols,'ECP_RESUME CCP_REM CCP_VCANCEL CCP_ECHO CN_NORMAL CCP_UPPER CCP_NAVIGATE CPX_DISPATCH CCP_LOAD MP02')
    imports.update(H_READER=0x288d,H_NONEMPTY=0x1ed0,H_DIAGNOSTIC=0x20dc,H_RCMD=0x288a,ROMWBW=int(rc))
    imports.update(take(transport,'SERVICE PUT0 POLLIRQ'))
    imports.update(take(symbols,'CCP_COUNT CCP_DATA'))
    imports.update(take(monitor,'CCP_CORE'))
    imports.update(take(shared,'BDOS CCP_WORD'))
    imports.update(commands)
    before,after=body('dispatch').split('@PUBLISH@')
    code=public_source(before+body('publish')+after)
    data,labels=asm('loop',0x3200,code,imports)
    put(segment,0x3200,data,0x3300)
    return take(labels,'TOP DISPATCH FINAL')

# Bank 2 data reservations. A private descriptor has the same numerical
# address as the host descriptor but has no authority across service calls.
RAM={'HCAP':(0x38f8,4), 'KIND_BYTE':(0x391e,1),
     'FRAME1':(0x3990,256), 'HISTBASE':(0x3b40,384),
     'LINE':(0x3cf7,255), 'FRAME2':(0x3df6,256),
     'FIELDS':(0x3fbd,67), 'V_EXPBUF':(0x4c00,128), 'HLEN':(0x35b0,2)}
HISTORY=dict(H_PREV=0x4920,H_NEXT=0x4923,H_CLEAR=0x4926,H_STORE=0x4929,H_COLD=0x492c)

def reservations():
    spans=sorted((start,start+size) for start,size in RAM.values())
    assert all(0x3200<=lo<hi<=0x5200 for lo,hi in spans)
    assert all(a[1]<=b[0] for a,b in zip(spans,spans[1:]))
    return spans

def history(asm,put,segment,keys,editor):
    base=RAM['HISTBASE'][0]
    imports=take(keys,'CCP_COUNT CCP_DATA CCP_EDCUR GET0 KEYOUT READAT WRITEAT')
    imports.update(take(editor,'CCP_EDDRAW CCP_EDGET'))
    imports.update(HLEN=RAM['HLEN'][0],HISTBASE=base,HISTDATA=base+10,CCP_HPOS=base+6,
                   CCP_HTMP=base+7,CCP_HSKIP=base+8,HCAP=RAM['HCAP'][0],HADDR=RAM['HCAP'][0]+2,
                   PDEND=0x72f4,PDLOW=0x6ef4,REJOIN=0x26c0)
    code,entries=asm('history',HISTORY['H_PREV'],public_source(body('history')),imports)
    assert take(entries,' '.join(HISTORY))==HISTORY
    put(segment,HISTORY['H_PREV'],code,0x4b40)
