# Dynamic extent table on expanded Z80 emulators, separate

| Profile | Test | Assembled (B) | Scratch in slot (B) | Spare (B) | Guest result | 63 KiB runs |
|---|---|---:|---:|---:|---|---:|
| cp63 | single | 503 | 0 | 9 | Pass | 2 |
| cp63 | eight | 503 | 0 | 9 | Pass | 2 |
| cp63 | alias | 503 | 0 | 9 | Alias detected | 0 |
| rc63 | single | 495 | 7 | 10 | Pass | 2 |
| rc63 | eight | 495 | 7 | 10 | Pass | 2 |
| rc63 | alias | 495 | 7 | 10 | Alias detected | 0 |

## Disk, emulator and original terminal capture hashes

Timing can change console hashes.

~~~
boot-single-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 101511cd8d1d12359d41e4945ff993836d049693230f49e99670bffeccb83b05
5858ddabc48a5111e75103ff3333a3b448025e172b6a68d0345323f8a7b9e3d9  boot-single-cp63.log
boot-eight-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 101511cd8d1d12359d41e4945ff993836d049693230f49e99670bffeccb83b05
5858ddabc48a5111e75103ff3333a3b448025e172b6a68d0345323f8a7b9e3d9  boot-eight-cp63.log
boot-alias-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 101511cd8d1d12359d41e4945ff993836d049693230f49e99670bffeccb83b05
df357a54e859e58e81c18563fd66f5bc5e58ec59e934df8181009ea4f878448a  boot-alias-cp63.log
boot-single-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim b64157e62e8d10b66b4264a43c7c6f7fe6f59176541712577fcc7ad1fc0d56da
2d0f49b925f6e7c042e66e1f92c30a647ac55f03c9f702da1cef593752235eb7  boot-single-rc63.log
boot-eight-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim b64157e62e8d10b66b4264a43c7c6f7fe6f59176541712577fcc7ad1fc0d56da
2d0f49b925f6e7c042e66e1f92c30a647ac55f03c9f702da1cef593752235eb7  boot-eight-rc63.log
boot-alias-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim b64157e62e8d10b66b4264a43c7c6f7fe6f59176541712577fcc7ad1fc0d56da
95dc1633db24ff50dee8f3d8dac67ef6637e74d02abf687063578466ca305939  boot-alias-rc63.log
~~~
