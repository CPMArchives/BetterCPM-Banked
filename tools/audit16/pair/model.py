"""Exhaustive stored-byte model. Runs independently of the cpmsim guest."""
import json

if not __debug__:
    raise SystemExit("Assertions required")

def decode(tag, check):
    if tag in (0,16,19) and check==255-tag:
        return ('idle-or-published',tag)
    if tag & 0xe0 in (0x80,0xc0) and tag ^ check == 255:
        return ('borrowed' if tag<192 else 'restoring',tag&31)
    return None

def flip(byte,index,other):
    return (other,byte[1]) if index==0 else (byte[0],other)

active=[(phase+u,255^(phase+u)) for phase in (128,192) for u in range(32)]
idle=[(v,255-v) for v in (0,16,19)]
valid=active+idle
assert {(a,b) for a in range(256) for b in range(256) if decode(a,b)}==set(valid)
counts=dict(active=0, published_or_idle=0, torn=0, paired_wrong_owner=0)
for pair in valid:
    for index in (0,1):
        for replacement in range(256):
            if replacement==pair[index]:continue
            result=decode(*flip(pair,index,replacement))
            if pair in active:
                assert result is None
                counts['active']+=1
            else:
                assert result is None
                counts['published_or_idle']+=1
for u in range(32):
    borrowed,claimed=active[u],active[32+u]
    for before,after in [(idle[0],borrowed),(borrowed,claimed)]+[(claimed,end) for end in idle]:
        for i in (0,1):
            assert decode(*flip(before,i,after[i])) is None
            counts['torn']+=1
    for phase in (128,192):
        for wrong in range(32):
            if wrong==u:continue
            other=phase+wrong
            assert decode(other,255^other)[1]==wrong
            counts['paired_wrong_owner']+=1
print(json.dumps(counts))
