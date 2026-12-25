# Isolated 128-byte allocation results

Each row covers a cold start, storage operations and a second cold start. BIG.COM checks the complete TPA through FCFFh. MMS counts include repeated verification of the same allocation.

| Profile | Case | Resident bytes | Spare | MMS passes | BIG passes | TPA bytes |
|---|---|---:|---:|---:|---:|---:|
| cp63 | normal | 479 | 33 | 9 | 2 | 64512 |
| cp63 | early | 479 | 33 | 9 | 2 | 64512 |
| cp63 | wide | 479 | 33 | 8 | 2 | 64512 |
| rc63 | normal | 460 | 52 | 9 | 2 | 64512 |
| rc63 | early | 460 | 52 | 9 | 2 | 64512 |
| rc63 | wide | 460 | 52 | 8 | 2 | 64512 |

## Original terminal capture hashes

Timing and terminal output can vary between runs.

~~~
ee7b43ca53aa66d4ef3e7bf8547d5fa39620982fbd1badab4ffa274c429f2d0a  boot-normal-cp63.log
ee7b43ca53aa66d4ef3e7bf8547d5fa39620982fbd1badab4ffa274c429f2d0a  boot-early-cp63.log
afcfb1bce1bc98d98e44e91f2c7708f42ce45eec24ca21cf6da64afd1755198c  boot-wide-cp63.log
322a3f9625b9389170cb0209764770952cad9322e1ef725cb0c3bc07b67455fc  boot-normal-rc63.log
322a3f9625b9389170cb0209764770952cad9322e1ef725cb0c3bc07b67455fc  boot-early-rc63.log
cce4933e64f0387c4fc29c3f993e646dd14d72bdbc247546c7ad2a53ad607b76  boot-wide-rc63.log
~~~
