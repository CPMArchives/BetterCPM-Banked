# Per-owner accounting results

Measured marker intervals converted to ms at 7.372 MHz. Each cell is total / longest measured call. Totals include clearing the 1 KiB array and probe overhead. Single uses its full interval as an upper estimate of the time inside the call. Batch and page totals include instrumentation between calls. Validation, formatting and the before/after INFO calls are outside the intervals.

## cpmsim EXX

| Fixture | Single | Batch | Page |
|---|---:|---:|---:|
| Empty | 6.87 / 6.87 | 25.86 / 1.43 | 302.18 / 1.17 |
| Mixed, four objects | 8.90 / 8.90 | 27.89 / 2.96 | 302.68 / 1.67 |
| After transfer | 8.13 / 8.13 | 27.12 / 2.19 | 302.68 / 1.67 |
| After FREE | 8.84 / 8.84 | 27.83 / 2.96 | 302.62 / 1.61 |
| After FREEALL | 7.18 / 7.18 | 26.17 / 1.73 | 302.50 / 1.48 |
| Full-size reservation | 8.72 / 8.72 | 27.70 / 2.96 | 302.50 / 1.48 |
| Released | 6.87 / 6.87 | 25.86 / 1.43 | 302.18 / 1.17 |
| 1,024 objects | 173.95 / 173.95 | 192.94 / 47.93 | 469.26 / 5.60 |
| 4,590 objects | 749.57 / 749.57 | 768.56 / 47.93 | 1044.88 / 5.60 |
| 4,078 survivors | 716.57 / 716.57 | 735.56 / 47.93 | 1011.89 / 4.07 |
| Plus 37-run reservation | 721.06 / 721.06 | 740.05 / 47.93 | 1016.37 / 7.24 |
| 512 survivors | 140.95 / 140.95 | 159.94 / 39.08 | 436.26 / 3.52 |
| Empty again | 6.87 / 6.87 | 25.86 / 1.43 | 302.18 / 1.17 |

## RC2014 RomWBW

| Fixture | Single | Batch | Page |
|---|---:|---:|---:|
| Empty | 6.85 / 6.85 | 25.61 / 1.41 | 298.34 / 1.15 |
| Mixed, four objects | 8.57 / 8.57 | 27.33 / 2.63 | 298.84 / 1.65 |
| After transfer | 7.96 / 7.96 | 26.73 / 2.02 | 298.84 / 1.65 |
| After FREE | 8.51 / 8.51 | 27.27 / 2.63 | 298.78 / 1.59 |
| After FREEALL | 7.17 / 7.17 | 25.93 / 1.71 | 298.66 / 1.47 |
| Full-size reservation | 8.38 / 8.38 | 27.15 / 2.63 | 298.66 / 1.47 |
| Released | 6.85 / 6.85 | 25.61 / 1.41 | 298.34 / 1.15 |
| 1,024 objects | 155.56 / 155.56 | 174.33 / 42.85 | 447.05 / 4.95 |
| 4,590 objects | 668.47 / 668.47 | 687.23 / 42.85 | 959.96 / 4.95 |
| 4,078 survivors | 635.79 / 635.79 | 654.55 / 42.85 | 927.28 / 3.74 |
| Plus 37-run reservation | 639.64 / 639.64 | 658.40 / 42.85 | 931.13 / 6.43 |
| 512 survivors | 122.88 / 122.88 | 141.65 / 34.00 | 414.37 / 3.19 |
| Empty again | 6.85 / 6.85 | 25.61 / 1.41 | 298.34 / 1.15 |

## Verified T-states and original trace digests

The number after each variant is the banked image length before cp padding. Entries follow table order. Each pair of cycles matched. The digest includes untimed boot and console intervals which may vary across runs. Reproduction generates full traces locally.

~~~text
cp single 2997 50614/50614 65608/65608 59966/59966 65155/65155 52965/52965 64249/64249 50614/50614 1282346/1282346 5525834/5525834 5282578/5282578 5315634/5315634 1039090/1039090 50614/50614
trace SHA-256 8140676b41614fc7bfb80b49cc9d10f3c8d88c3edf8ea8cee165142fe6931d35

cp batch 3011 190606/10528 205600/21812 199958/16170 205147/21812 192957/12721 204241/21812 190606/10528 1422338/353347 5665826/353362 5422570/353362 5455626/353362 1179082/288097 190606/10528
trace SHA-256 4f75e176c21a5e1bcd6cc7c380d92f43e6f6accae83f6914cd6bb257aae4d66a

cp page 3007 2227663/8591 2231373/12301 2231373/12301 2230920/11848 2230014/10942 2230014/10942 2227663/8591 3459395/41301 7702883/41301 7459627/30035 7492683/53354 3216139/25958 2227663/8591
trace SHA-256 92fbda990a8e97e6f53b9e34eba3f83eaece1cfa84574c997109c9667d083427

cp control 3011 stale scan detected, rescan and 127 owners verified twice
trace SHA-256 99a7639b9ef01eeca7411bba36d9289a16ac07287937d417511dc29cb96a65c2

cp regression 2997 19 matched allocation boundaries twice
trace SHA-256 972d83da1fb321ad183a9f6782c5607b30fd8e7ce153218d9120eb4cd052cb31

cp batreg 3011 19 matched allocation boundaries twice
trace SHA-256 811bae05d496c5d7cbb14e538dc4ca133ea95b278e4b195131dc38fd30309985

rc single 2998 50503/50503 63166/63166 58691/58691 62713/62713 52857/52857 61800/61800 50503/50503 1146806/1146806 4927964/4927964 4687042/4687042 4715424/4715424 905884/905884 50503/50503
trace SHA-256 ef28527a8f04a3d9e871ff9a0edba87340a4a8dac54afbd5e387c7591c23f47c

rc batch 3012 188830/10417 201493/19367 197018/14892 201040/19367 191184/12613 200127/19360 188830/10417 1285133/315876 5066291/315891 4825369/315891 4853751/315891 1044211/250626 188830/10417
trace SHA-256 6b318b43d3da4970b6b1e7c069c33948ea460ba53ce84387430fbd368e00c771

rc page 3008 2199358/8480 2203071/12193 2203071/12193 2202618/11740 2201712/10834 2201712/10834 2199358/8480 3295661/36521 7076819/36521 6835897/27589 6864279/47401 3054739/23512 2199358/8480
trace SHA-256 194160843eb01e5ee1f332caaba1bebc8402e484e117cae90c3a63798a8cf9ad

rc control 3012 stale scan detected, rescan and 127 owners verified twice
trace SHA-256 189b0ee5d8cb9bb57a33b3c675110f7f8b873dbe29af66ff2320da58b2a9531a

rc regression 2998 19 matched allocation boundaries twice
trace SHA-256 68aeaa0df97c7f705a0dc7a8e9e720441d3d5ae0447760e4561a81a2f041172c

rc batreg 3012 19 matched allocation boundaries twice
trace SHA-256 ba15ea321ddb52ebb9d270a5bb525e5fa071a888a786d28af2a39fa8c6e88466
~~~
