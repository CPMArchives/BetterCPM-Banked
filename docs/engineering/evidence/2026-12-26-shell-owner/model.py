"""Host model only. One live shell, no concurrent ordinary changes.
B uses a separate flag and an ordinary count. C uses the manager slot.
Cut after every completed operation. Then abandon twice.
"""
def run(variant, order, others, cut):
    count=others
    flag=False
    for step in order[:cut]:
        if step=='+':
            if count==255:
                break
            count+=1
        elif step=='-':
            assert count
            count-=1
        else:
            flag=step=='S'
    for _ in range(2):
        if variant=='B' and flag:
            if not count:
                return 'underflow'
            count-=1
        flag=False
    return ('lost' if count<others else 'leak' if count>others else 'ok')

from collections import Counter
for variant,order in [('B','+SC-'),('B','+S-C'),('B','S+C-'),('B','S+-C'),('C','SC')]:
    outcomes=Counter(run(variant,order,n,k) for n in range(256) for k in range(len(order)+1))
    print(variant,order,dict(outcomes))
    assert (set(outcomes)=={'ok'})==(variant=='C')
# A release without an invocation check also clears a replacement session.
def release(active,source,checked):
    return active if checked and active!=source else None
assert release(2,1,False) is None
assert release(2,1,True)==2
assert release(2,2,True) is None
print('Untagged late cleanup clears a newer session in this model.')
