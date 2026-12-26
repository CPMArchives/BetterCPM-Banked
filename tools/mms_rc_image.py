"""Inject restart points into test commands only, never into the system core."""


def interruption(mode):
 def inject(name, text):
  # Force a firmware restart at a specific transition in the test installer.
  if name=='install' and mode in ('mmsearly','mmsmarked','mmsloaded'):
   cut={'mmsearly':'        CALL MARK','mmsmarked':'        LD HL,IMAGE','mmsloaded':'        LD HL,PUBLISH'}[mode]
   assert text.count(cut)==1
   text=text.replace(cut,'        LD BC,0F001H\n        JP FW\n'+cut)
  if name=='install' and mode=='mmsreplay':
   cut='        CALL MARK'
   assert text.count(cut)==1
   text=text.replace(cut,'''        LD HL,04380H
        LD IX,MARKER
        LD B,16
        CALL CHECKMARK
        JR NZ,NEWTEST
        LD BC,0F001H
        JP FW
NEWTEST:
'''+cut)
  if name=='recover' and mode in ('mmsretired','mmsopen'):
   cut='        LD E,8\n        CALL CHANGE' if mode=='mmsretired' else 'CHECKD: CALL READ'
   assert text.count(cut)==1
   text=text.replace(cut,'        LD BC,0F001H\n        JP FW\n'+cut)
  return text
 return inject
