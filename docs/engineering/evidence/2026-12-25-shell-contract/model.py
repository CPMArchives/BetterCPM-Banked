"""Logical reference only. No Z80 storage, filesystem or dispatcher emulation."""
from dataclasses import dataclass

@dataclass
class Frame:
    image: tuple
    state: bytes = b''

class Shells:
    def __init__(self, limit=3):
        self.limit = limit
        self.serial = 0
        self.hold = False
        self.clear()

    def clear(self):
        self.frames = []
        self.phase = 'idle'
        self.hold = False
        self.request = self.ticket = None
        return 'root'

    def register(self, loaded):
        if self.phase not in ('idle', 'waiting'):
            return 'busy'
        if len(self.frames) >= self.limit:
            return 'full'
        self.frames.append(Frame(loaded))
        self.hold = True
        self.phase = 'running'
        return 'ok'

    def leave(self, image, action, state=b'', line=b''):
        if self.phase != 'running' or self.frames[-1].image != image:
            return 'owner'
        if action not in ('run','exit','pause') or len(state)>16:
            return 'invalid'
        if action=='run':
            if not 1<=len(line)<=125 or any(c<32 or c>126 for c in line):
                return 'invalid'
            self.request = bytes(line)
            self.phase = 'queued'
        elif action=='exit':
            self.frames.pop()
            if not self.frames:
                return self.clear()
            self.phase = 'waiting'
            return 'ok'
        else:
            self.phase = 'paused'
        self.frames[-1].state = bytes(state)
        return 'ok'

    def wake(self):
        if self.phase!='paused':
            return 'busy'
        self.phase='waiting'
        return 'ok'

    def select(self, batch=False, pending=False, escape=False):
        # Each call represents a fresh boundary after the previous guest returned.
        if escape or self.phase in ('claim','running'):
            return self.clear()
        if batch:
            return 'submit'
        if pending:
            return 'pending'
        if self.phase in ('idle','paused'):
            return 'keyboard'
        if self.phase=='queued':
            line,self.request=self.request,None
            self.phase='waiting'
            return ('dispatch',line)
        if self.serial==65535:
            return self.clear()
        self.serial+=1
        self.ticket=self.serial
        self.phase='claim'
        return ('reload',self.frames[-1].image,self.ticket)

    def claim(self, loaded, ticket):
        if self.phase!='claim':
            return 'stale'
        if self.ticket!=ticket or self.frames[-1].image!=loaded:
            return self.clear()
        self.phase='running'
        self.ticket=None
        return self.frames[-1].state

    def unload(self):
        return 'busy' if self.hold else 'ok'
