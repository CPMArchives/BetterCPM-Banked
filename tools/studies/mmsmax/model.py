"""Reduced exhaustive model. Two slots per page to force frequent growth."""
from itertools import product
def fits(free,dcharge,pages,n):
    # Reference tries a specific size and consumes the next available unit
    # after each completed run if a table needs storage.
    left=list(free)
    if dcharge:
        if not left:return False
        left.pop(0)
    table=list(pages)
    while n:
        if not left:return False
        last=left.pop(0)
        n-=1
        while n and left and left[0]==last+1:
            n-=1
            last=left.pop(0)
        for i,used in enumerate(table):
            if used==2:continue
            if used==0:
                if not left:return False
                left.pop(0)
            table[i]+=1
            break
        else:return False
    return True

def estimate(bits,dcharge,pages):
    # Reduced streaming predictor and four-unit checkpoints.
    slots=iter(charge for used in pages for charge in
               ([1,0] if used==0 else [0] if used==1 else []))
    cap=sum(bits)-dcharge
    if cap<=0:return 0
    pending=dcharge
    inside=False
    seen=0
    for pos,available in enumerate(bits):
        if pos%4==0:
            unread=cap-seen+pending
            if not unread:return cap
            if unread==len(bits)-pos:
                if inside or cap==seen:return cap
                charge=next(slots,None)
                return seen if charge is None else cap-charge
        if not available:
            inside=False
            continue
        if not inside:
            if pending:
                pending=0
                continue
            pending=next(slots,None)
            if pending is None:return seen
            cap-=pending
            inside=True
        seen+=1
    return cap

assert __debug__
states=attempts=0
for bits in product((0,1),repeat=12):
    free=[i for i,b in enumerate(bits) if b]
    for dcharge in (0,1):
        for pages in product(range(3),repeat=3):
            states+=1
            maximum=estimate(bits,dcharge,pages)
            for n in range(1,len(free)+2):
                attempts+=1
                assert fits(free,dcharge,pages,n)==(n<=maximum),(bits,dcharge,pages,n,maximum)
print(states,'states,',attempts,'allocation trials verified')
