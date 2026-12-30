"""Managed seven-bit terminal for the staged BASIC console."""
import os,time,select,re
from test_romwbw_system import Terminal

class Managed(Terminal):
    prefix=False
    returns=0
    receipts=0
    def drain(self,timeout):
        if not select.select([self.master],[],[],timeout)[0]:
            assert self.process.poll() is None
            return
        chunk=os.read(self.master,65536)
        assert chunk
        for x in chunk:
            if self.prefix:
                self.prefix=False
                if x==46:
                    self.receipts+=1
                    continue
                if x==43:
                    self.returns+=1
                    continue
                assert x==30,(x,self.data[-120:])
            elif x==30:
                self.prefix=True
                continue
            self.data.append(x)

    def expect(self,pattern,timeout=75):
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            match=re.search(pattern,self.data[self.cursor:].decode('latin1'))
            if match:
                self.cursor+=match.end()
                return match.group()
            self.drain(.1)
        raise AssertionError((pattern,self.returns,self.data[-270:]))

class Paste:
    # Data already transmitted but still on the wire also consumes credit.
    def __init__(self,t,data,wire):
        self.t=t
        self.data=data
        self.wire=wire
        self.start=t.returns
        self.sent=0

    def outstanding(self):
        n=self.sent-(self.t.returns-self.start)
        assert 0<=n<=8,n
        return n

    def fill(self):
        while self.sent<len(self.data) and self.outstanding()<8:
            ch=self.data[self.sent:self.sent+1]
            self.wire(ch*2 if ch==b'\x1d' else ch)
            self.sent+=1

    def finish(self):
        deadline=time.monotonic()+150
        while self.sent<len(self.data) or self.outstanding():
            assert time.monotonic()<deadline,(self.sent,self.outstanding(),self.t.data[-120:])
            self.fill()
            self.t.drain(.1)
            assert b"BAD" not in self.t.data[-60:],(self.sent,self.outstanding(),self.t.data[-70:])
