import unittest
from model import Shells

# Drive, user, basename, medium generation, image fingerprint, state schema.
A=(0,0,'MENU',3,501,1)
B=(0,1,'FILES',3,711,1)

class Contract(unittest.TestCase):
    def setUp(self):
        self.m=Shells()
        self.assertEqual(self.m.register(A),'ok')

    def run_line(self, image=A, text=b'FILES', state=b'parent'):
        self.assertEqual(self.m.leave(image,'run',state,text),'ok')
        self.assertEqual(self.m.select(),('dispatch',text))

    def resume(self, image, state):
        op,ident,ticket=self.m.select()
        self.assertEqual((op,ident),('reload',image))
        self.assertEqual(self.m.claim(image,ticket),state)
        return ticket

    def test_recursive_names_and_full_stack(self):
        self.run_line(A,b'MENU')
        self.assertEqual(self.m.register(A),'ok')
        self.run_line(A,b'FILES',b'child')
        self.assertEqual(self.m.register(B),'ok')
        self.run_line(B,b'MENU',b'third')
        self.assertEqual(self.m.register(A),'full')
        for image,state in [(B,b'third'),(A,b'child'),(A,b'parent')]:
            self.resume(image,state)
            self.m.leave(image,'exit')
        self.assertEqual(self.m.select(),'keyboard')

    def test_order(self):
        self.m.leave(A,'run',b'first',b'BIG')
        self.assertEqual(self.m.register(B),'busy')
        self.assertEqual(self.m.select(True,True),'submit')
        self.assertEqual(self.m.select(False,True),'pending')
        self.assertEqual(self.m.select(),('dispatch',b'BIG'))
        self.assertEqual(self.m.select(True),'submit')
        self.resume(A,b'first')

    def test_lengths_and_ownership(self):
        self.assertEqual(self.m.leave(B,'exit'),'owner')
        for state,line in [(bytes(17),b'x'),(b'',b''),(b'',b'x'*126),(b'',b'x\r')]:
            self.assertEqual(self.m.leave(A,'run',state,line),'invalid')
        self.run_line(A,b'x'*125,bytes(range(16)))
        self.resume(A,bytes(range(16)))

    def test_stale_ticket(self):
        self.run_line()
        old=self.resume(A,b'parent')
        self.assertEqual(self.m.claim(A,old),'stale')
        self.run_line()
        self.m.select()
        self.assertEqual(self.m.claim(A,old),'root')

    def test_identity_mismatch(self):
        for i,value in enumerate((1,1,'OTHER',4,502,2)):
            self.m.clear()
            self.m.register(A)
            self.run_line()
            ticket=self.m.select()[2]
            self.assertEqual(self.m.claim(A[:i]+(value,)+A[i+1:],ticket),'root')
            self.assertEqual(self.m.unload(),'ok')

    def test_failed_reload_once(self):
        self.run_line()
        self.assertEqual(self.m.select()[0],'reload')
        self.assertEqual(self.m.select(),'root')
        self.assertEqual(self.m.select(),'keyboard')

    def test_unexpected_warm_boot(self):
        self.assertEqual(self.m.select(),'root')
        self.assertEqual(self.m.unload(),'ok')

    def test_pause_wake_unload(self):
        self.m.leave(A,'pause',b'position')
        self.assertEqual(self.m.select(),'keyboard')
        self.assertEqual(self.m.unload(),'busy')
        self.assertEqual(self.m.wake(),'ok')
        self.resume(A,b'position')
        self.assertEqual(self.m.unload(),'busy')
        self.assertEqual(self.m.leave(A,'exit'),'root')
        self.assertEqual(self.m.unload(),'ok')

    def test_escape_preempts_queues(self):
        self.run_line()
        self.m.register(B)
        self.assertEqual(self.m.select(True,True,True),'root')
        self.assertEqual(self.m.frames,[])
        self.assertEqual(self.m.unload(),'ok')

    def test_exhausted_ticket(self):
        self.run_line()
        self.m.serial=65535
        self.assertEqual(self.m.select(),'root')

if __name__=='__main__':
    unittest.main()
