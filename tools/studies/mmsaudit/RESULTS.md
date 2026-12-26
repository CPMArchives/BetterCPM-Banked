# System bank observations and MMS timings

## cp63

Intervals ending at kernel entry or probe boundary. The boot row includes firmware.

| Interval | Reads | Writes | Lowest | Highest |
|---|---:|---:|---|---|
| Boot to first INIT | 0 | 0 | — | — |
| INIT to first probe | 0 | 0 | — | — |
| Live table during storage workload | 0 | 0 | — | — |
| Warm return after second fill | 0 | 0 | — | — |
| COLD through Verify and Boot to probe | 0 | 0 | — | — |

T-states including CALL and RET. Both sweeps agree. Append and front restore a deleted record.

| Records | Count | Write first | Read first | Write last | Read last | Free last | Append | Free first | Insert first |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1092 | 4140 | 4153 | 4140 | 4153 | 1257 | 1667 | 1257 | 1667 |
| 8 | 3815 | 4140 | 4153 | 7339 | 7352 | 4456 | 7589 | 5719 | 3026 |
| 32 | 13151 | 4140 | 4153 | 18307 | 18320 | 15424 | 27893 | 20215 | 6554 |
| 128 | 50495 | 4140 | 4153 | 62179 | 62192 | 59296 | 109109 | 78199 | 20666 |
| 256 | 100287 | 4140 | 4153 | 120675 | 120688 | 117792 | 217397 | 155511 | 39482 |
| 512 | 199871 | 4140 | 4153 | 237667 | 237680 | 234784 | 433973 | 310135 | 77114 |

| Alternating holes | T-states | Estimated ms at 7.372 MHz |
|---|---:|---:|
| Allocate 256 units | 5294669 | 718.21 |
| Read ordinal 255 | 257878 | 34.98 |
| Release | 9928146 | 1346.74 |
| Fail 257 and roll back | 15223127 | 2064.99 |

~~~
boot-study-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim fa6ebdf2f29dc2ad9534e3d8f60d5032cbb2c128c0a98d082e49c368f18ba0b0
Console SHA-256 856f066a4f46db1dce43904f583441b06cd7363bd673fdb4fbb5e29aaf0d2f1e
~~~

## rc63

Intervals ending at kernel entry or probe boundary. The boot row includes firmware.

| Interval | Reads | Writes | Lowest | Highest |
|---|---:|---:|---|---|
| Boot to first INIT | 33306 | 526 | 1000 | 11ff |
| INIT to first probe | 0 | 0 | — | — |
| Live table during storage workload | 0 | 0 | — | — |
| Warm return after second fill | 0 | 0 | — | — |
| COLD through Verify and Boot to probe | 0 | 0 | — | — |

T-states including CALL and RET. Both sweeps agree. Append and front restore a deleted record.

| Records | Count | Write first | Read first | Write last | Read last | Free last | Append | Free first | Insert first |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 597 | 3705 | 3718 | 3705 | 3718 | 762 | 1010 | 762 | 1010 |
| 8 | 3320 | 3705 | 3718 | 6904 | 6917 | 3961 | 6932 | 5224 | 2369 |
| 32 | 12656 | 3705 | 3718 | 17872 | 17885 | 14929 | 27236 | 19720 | 5897 |
| 128 | 50000 | 3705 | 3718 | 61744 | 61757 | 58801 | 108452 | 77704 | 20009 |
| 256 | 99792 | 3705 | 3718 | 120240 | 120253 | 117297 | 216740 | 155016 | 38825 |
| 512 | 199376 | 3705 | 3718 | 237232 | 237245 | 234289 | 433316 | 309640 | 76457 |

| Alternating holes | T-states | Estimated ms at 7.372 MHz |
|---|---:|---:|
| Allocate 256 units | 5252702 | 712.52 |
| Read ordinal 255 | 257443 | 34.92 |
| Release | 9927651 | 1346.67 |
| Fail 257 and roll back | 15181160 | 2059.30 |

~~~
boot-study-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim f30b71e1c77075a1f6ee2aff548362eeebd792e7f17b8005f5e81d0df150fe27
Console SHA-256 53a6b1c20e05431d4c4e09c28b3ee2e5a1ede57689b684d9b16f82aafae7f98e
~~~
