"""Check captured Standard 1.4.1, Banked 1.0.1 and candidate console replies."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from audit_banked_cli import NAMES, EXTRA
from check_banked_calls import check

OPTIONS = ('/help','/h','/ver','/ver /help /bogus')
TRANSIENT = {'copy','dir','era','ren','type'}
NATIVE_UI = {'config','rsx','ver','dup','cpx','mount','admtst','ansitst','vt52tst'}
PROFILE = NATIVE_UI | {'stat','time'}


def compare(standard, previous, candidate, transient):
    for output in [standard,previous,candidate,transient]:
        for key, reply in output.items():
            check(reply['returned'] and reply['output'] not in ('','?'),key)
    check(len(NAMES)==48 and len(set(NAMES))==48,'inventory')
    report = {}
    for name in NAMES:
        if name=='sysgen':
            check(all('sysgen '+o in standard for o in OPTIONS),'Standard SYSGEN')
            report[name]='offline'
            continue
        def responses(result):
            return [result[name+' '+o]['output'] for o in OPTIONS]
        ref, old, new = map(responses,(standard,previous,candidate))
        if name in TRANSIENT:
            check(new[0]==transient[':'+name+' /help']['output'],name)
            check(new==old,name)
            report[name]='Standard transient help'
        elif name in PROFILE:
            check(old!=new,name)
            report[name]='Banked profile'
        else:
            check(ref==new,name)
            report[name]='identical'
        if name in ('link','zsm4'):
            continue
        help_text, short, ident, combined = new
        check('Usage:' in help_text and short==help_text and ident!=help_text,name)
        check(combined==(ident if name in ('r','w') else help_text),name+' precedence')
        if name in NATIVE_UI:
            check(name.upper()+' 1.0.2 (Banked)' in ident,name+' identity')
    def reply(key):
        return candidate[key]['output']
    check(previous['rsx list']['output']=='RSX rejected','baseline RSX')
    check(previous['ver /help']==previous['ver'],'baseline VER')
    check(reply('rsx list')==reply('rsx /l') and 'NDR  2.0' in reply('rsx list'),'providers')
    check('TPA available: 56K' in standard['rsx list']['output'],'Standard TPA')
    for cmd in ('rsx list','cpx list','ver /v'):
        check('TPA available: 62K' in reply(cmd),cmd)
    check(reply('mount')==reply('mount /list'),'mount default')
    check('CP/M 2.2 Compatible System' in reply('ver /banner'),'banner')
    check('Maximum loadable COM: 63488 bytes' in reply('stat mem'),'memory')
    for cmd in ('rsx /helpful','ver /verbose','rsx list extra'):
        check('Usage:' not in reply(cmd) and 'TPA available:' not in reply(cmd),cmd)
    return dict(utilities=report, options=OPTIONS, extra=EXTRA,
                examples={key:reply(key) for key in ('rsx list','ver /help','ver /v','cpx list')},
                query_digests={label:sha256(json.dumps({k:v for k,v in data.items()
                    if k not in EXTRA and not k.startswith('mount /list ')},sort_keys=True).encode()).hexdigest()
                    for label,data in [('standard',standard),('previous',previous),('candidate',candidate)]})


if __name__=='__main__':
    print(json.dumps(compare(*(json.loads(Path(p).read_text()) for p in sys.argv[1:])),indent=2))
