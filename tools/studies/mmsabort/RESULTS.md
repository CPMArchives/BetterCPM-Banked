# Q7.7 isolated runs

Final banked recovery. Each block includes the runner output, selected console lines and the marker check. Trace columns are marker, elapsed guest T-states since the prior marker, monitored reads, writes, lowest address and highest address. Timing includes client code.

## cp

~~~
boot-study-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 7989423840884bb1ddb22b15f490cdabd8850c22ffaed084eb10e1c2ad2778df
units 65536
size 512
history 0xe9e
offset 0x73e
bank 1914 overlay 105 install 2174 client 555
pages 606
admtst
stat mem
big
config /set h hosthd z80hdb
mount h: z80hdb.dsk
type h:readme.txt
pip h:probe.com=a:ver.com[ov]
dir h:probe.com
mount h: /u
config /save
q5check
mmspages
cold
admtst
big
config /set h hosthd z80hdb
mount h: z80hdb.dsk
type h:readme.txt
pip h:probe.com=a:ver.com[ov]
dir h:probe.com
mount h: /u
config /save
q5check
mmspages
PASS boot-study-cp63
MMS PASS
MMU split 9000h   TPA 64512 bytes (63 KiB)
Maximum loadable COM: 64512 bytes
PASS 64512 through FCFFh
MMS PASS
MMS PASS
MMS PASS
PASS 64512 through FCFFh
MMS PASS
MMS PASS
0ea2                 844    849 RECOVER:
0ed5                 866    871 TEMPLATE:
boot-study-cp63 verified
240 216789 12 6 0501 0703
241 12886 0 0 ffff 0000
242 6329 0 0 ffff 0000
240 216789 12 6 0501 0703
239 220 0 0 ffff 0000
241 12878 0 0 ffff 0000
242 6329 0 0 ffff 0000
240 216789 12 6 0501 0703
241 12886 0 0 ffff 0000
242 6329 0 0 ffff 0000
240 216789 12 6 0501 0703
239 220 0 0 ffff 0000
241 12878 0 0 ffff 0000
242 6329 0 0 ffff 0000
~~~

## rc

~~~
boot-study-rc63 input 13309dcea38a807202e7bf48b5174c4ceced25d03c4d10276cc634e15ad69698 sim 4621cfa6b2c59b52d14f27cebed29792ca10ecb6675abbf85765d01c5336c4a6
units 65536
size 492
history 0xeb7
bank 1876 overlay 98 install 2136 client 555
pages 606
admtst
stat mem
big
config /set h hosthd z80hdb
mount h: usb0:/sigm/z80hdb.dsk
type h:readme.txt
pip h:probe.com=a:ver.com[ov]
dir h:probe.com
mount h: /u
config /save
q5check
mmspages
cold
admtst
big
config /set h hosthd z80hdb
mount h: usb0:/sigm/z80hdb.dsk
type h:readme.txt
pip h:probe.com=a:ver.com[ov]
dir h:probe.com
mount h: /u
config /save
q5check
mmspages
PASS boot-study-rc63
MMS PASS
MMU split 8000h   TPA 64512 bytes (63 KiB)
Maximum loadable COM: 64512 bytes
PASS 64512 through FCFFh
MMS PASS
MMS PASS
MMS PASS
PASS 64512 through FCFFh
MMS PASS
MMS PASS
0ebb                 856    861 RECOVER:
0ef2                 879    884 TEMPLATE:
boot-study-rc63 verified
240 212554 12 6 0501 0703
241 12088 0 0 ffff 0000
242 6332 0 0 ffff 0000
240 212554 12 6 0501 0703
239 238 0 0 ffff 0000
241 12080 0 0 ffff 0000
242 6332 0 0 ffff 0000
240 212554 12 6 0501 0703
241 12088 0 0 ffff 0000
242 6332 0 0 ffff 0000
240 212554 12 6 0501 0703
239 238 0 0 ffff 0000
241 12080 0 0 ffff 0000
242 6332 0 0 ffff 0000
~~~
