# cpmsim NMI entry traces

Each loop completed two normal cycles. The two stop-on-entry cases per loop terminate deliberately before the vector executes. Byte pairs are in ascending memory order. Bank is decimal.

~~~
exx
boot-study-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim e2d28dd6faf93faeb35a3eb50b3e323e2c7f708587a5aa953e48b6c9a374a7ea
bank 1924 overlay 105 install 3945 client 261
normal
marker 204 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
marker 202 wp=00
marker 204 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
marker 202 wp=00
forced
marker 204 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
entry pc=ffb0 sp=0008 bank=256 split=9000 wp=00 iff=0 before=5a5a vector=5a5a
land pc=0066 sp=0006 after=b0ff
protected
marker 204 wp=00
marker 201 wp=00
port23 40
entry pc=0135 sp=b000 bank=1 split=9000 wp=c0 iff=0 before=1601 vector=2020
land pc=0066 sp=affe after=1601
fixed
boot-study-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim e2d28dd6faf93faeb35a3eb50b3e323e2c7f708587a5aa953e48b6c9a374a7ea
bank 1987 overlay 99 install 4008 client 261
normal
marker 204 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
marker 202 wp=00
marker 204 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
marker 202 wp=00
forced
marker 204 wp=00
marker 201 wp=00
marker 202 wp=00
marker 201 wp=00
entry pc=ffb0 sp=aff6 bank=256 split=9000 wp=00 iff=0 before=0000 vector=5a5a
land pc=0066 sp=aff4 after=b0ff
protected
marker 204 wp=00
marker 201 wp=00
port23 40
entry pc=0135 sp=b000 bank=1 split=9000 wp=c0 iff=0 before=1601 vector=2020
land pc=0066 sp=affe after=1601
~~~
