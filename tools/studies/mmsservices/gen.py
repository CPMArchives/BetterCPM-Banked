from pathlib import Path
def generate():
 return """        ASEG
        ORG 09000H
        DI
        LD SP,0B000H
        ; @enter@
        JP TEST
"""+Path('services.mac').read_text()+"""
TEST:   LD HL,TABLE
        LD DE,TABLE+1
        LD BC,255
        LD (HL),0
        LDIR
"""+Path('suite.mac').read_text()+"""
        LD DE,OK
        JR EXIT
BAD:    LD DE,FAILED
EXIT:   ; @leave@
        LD C,9
        CALL 5
        JP 0
OK:     DB 'MMS PASS$'
FAILED:   DB 'MMS FAIL $'
        END
"""
if __name__=='__main__':Path('probe.mac').write_text(generate())
