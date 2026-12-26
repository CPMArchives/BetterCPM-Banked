# Isolated BIOS exit measurements

| Measurement | cpmsim EXX | RomWBW |
|---|---:|---:|
| Fixed kernel with scratch | 512 | 492 + 7 |
| Banked service image including probes | 2026 | 1994 |
| Remaining through 0FFFh | 22 | 54 |
| Existing overlay bytes | 105 | 98 |
| Recovery stack start to end inclusive | FFAFh–FFCEh | FE91h–FEB0h |
| Observed high water | 14 | 14 |
| 64,512-byte COM through FCFFh | twice | twice |

No additional common bytes. Both runs used G32 separate arrays and 65,536 payload units. Unchanged RCZ80_std ROM checked by runner. Compared with mmsabort the banked image grew 112 and 118 bytes respectively. Watch columns are marker, elapsed guest T-states, reads, writes and address bounds for the serial region. Marker 240 starts a return, 239 a direct exit. Marker 14 measures observed depth after cleanup and 241 follows restoration before BIOS reentry. 244 and 245 confirm the independent verifier. The elapsed counts at 14 plus 241 include instrumentation and exclude the BIOS warm boot itself. At 7.372 MHz the full case is about 2.5 seconds. No worst-case bound is implied.

~~~text
boot-study-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 7989423840884bb1ddb22b15f490cdabd8850c22ffaed084eb10e1c2ad2778df
units 65536
size 512
history 0xebd
offset 0x7b0
bank 2026 overlay 105 install 2291 client 410
pages 422
boot-study-cp63 verified. Exit markers and stack high-water samples
240 349753 12 9 0501 0704
14 12840 0 0 ffff 0000
241 8687 0 0 ffff 0000
244 219257 86 0 0501 0704
239 31138730 12 762 0501 07ff
14 18586322 0 0 ffff 0000
241 8687 0 0 ffff 0000
245 3984743 65543 3 0501 07ff
240 349753 12 9 0501 0704
14 12840 0 0 ffff 0000
241 8687 0 0 ffff 0000
244 219257 86 0 0501 0704
239 31138730 12 762 0501 07ff
14 18586322 0 0 ffff 0000
241 8687 0 0 ffff 0000
245 3984743 65543 3 0501 07ff
boot-study-rc63 input 13309dcea38a807202e7bf48b5174c4ceced25d03c4d10276cc634e15ad69698 sim 4621cfa6b2c59b52d14f27cebed29792ca10ecb6675abbf85765d01c5336c4a6
units 65536
size 492
history 0xed6
bank 1994 overlay 98 install 2259 client 410
pages 422
admtst
boot-study-rc63 verified. Exit markers and stack high-water samples
240 344897 12 9 0501 0704
14 12024 0 0 ffff 0000
241 8708 0 0 ffff 0000
244 217135 86 0 0501 0704
239 30978672 12 762 0501 07ff
14 18498911 0 0 ffff 0000
241 8708 0 0 ffff 0000
245 3953122 65543 3 0501 07ff
240 344897 12 9 0501 0704
14 12024 0 0 ffff 0000
241 8708 0 0 ffff 0000
244 217135 86 0 0501 0704
239 30978672 12 762 0501 07ff
14 18498911 0 0 ffff 0000
241 8708 0 0 ffff 0000
245 3953122 65543 3 0501 07ff
~~~
