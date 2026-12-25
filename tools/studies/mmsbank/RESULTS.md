# System-bank metadata and caller buffers on expanded Z80 emulators

| Profile | Test | Assembled (B) | Scratch in slot (B) | Spare (B) | Guest result | 63 KiB runs |
|---|---|---:|---:|---:|---|---:|
| cp63 | single | 512 | 0 | 0 | Pass | 2 |
| cp63 | eight | 512 | 0 | 0 | Pass | 2 |
| cp63 | alias | 512 | 0 | 0 | Alias detected | 0 |
| rc63 | single | 504 | 7 | 1 | Pass | 2 |
| rc63 | eight | 504 | 7 | 1 | Pass | 2 |
| rc63 | alias | 504 | 7 | 1 | Alias detected | 0 |

## Disk, emulator and original terminal capture hashes

Timing can change console hashes.

~~~
boot-single-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 101511cd8d1d12359d41e4945ff993836d049693230f49e99670bffeccb83b05
69ba5687a08b3cf6819e8a39a158f545811d53064a68ab3d434266103ce2852b  boot-single-cp63.log
boot-eight-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 101511cd8d1d12359d41e4945ff993836d049693230f49e99670bffeccb83b05
69ba5687a08b3cf6819e8a39a158f545811d53064a68ab3d434266103ce2852b  boot-eight-cp63.log
boot-alias-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 101511cd8d1d12359d41e4945ff993836d049693230f49e99670bffeccb83b05
df357a54e859e58e81c18563fd66f5bc5e58ec59e934df8181009ea4f878448a  boot-alias-cp63.log
boot-single-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim b64157e62e8d10b66b4264a43c7c6f7fe6f59176541712577fcc7ad1fc0d56da
e09f2705a39c66ac74d7787824ffac581429916d95d4417c341745987bb7bb6b  boot-single-rc63.log
boot-eight-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim b64157e62e8d10b66b4264a43c7c6f7fe6f59176541712577fcc7ad1fc0d56da
e09f2705a39c66ac74d7787824ffac581429916d95d4417c341745987bb7bb6b  boot-eight-rc63.log
boot-alias-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim b64157e62e8d10b66b4264a43c7c6f7fe6f59176541712577fcc7ad1fc0d56da
95dc1633db24ff50dee8f3d8dac67ef6637e74d02abf687063578466ca305939  boot-alias-rc63.log
~~~
