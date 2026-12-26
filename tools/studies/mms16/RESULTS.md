# Z80 results for 16-bit identifiers and 128-byte units

| Target | Case | Units | Payload KiB | Resident bytes | Spare | MMS passes | 63 KiB executions |
|---|---|---:|---:|---:|---:|---:|---:|
| cp63 | stock | 512 | 64 | 496 | 16 | 3 | 2 |
| cp63 | budget | 9984 | 1248 | 496 | 16 | 3 | 2 |
| cp63 | expanded | 16384 | 2048 | 496 | 16 | 3 | 2 |
| rc63 | stock | 512 | 64 | 482 | 30 | 3 | 2 |
| rc63 | budget | 11520 | 1440 | 482 | 30 | 3 | 2 |
| rc63 | expanded | 16384 | 2048 | 482 | 30 | 3 | 2 |

MMS passes cover first fill and verification, recheck and release after BIG, then a free count check after cold boot.

## Input, emulator and original console capture hashes

Timing may change capture hashes.

~~~
boot-stock-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim ab1c0afb540e117f2c2aaf2c841ccc5db3571c9b38f0ec17b9a9a49204b0100a
e9c21dc56ffbb70051fa7a0a3a7c1f4c1092be19289128d6f0a7b5ee66599160  boot-stock-cp63.log
boot-budget-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 67b2f0d90ac287fda661c39c268a35d6fbe9f15a65b4754a9f84cdac1c30bf66
e9c21dc56ffbb70051fa7a0a3a7c1f4c1092be19289128d6f0a7b5ee66599160  boot-budget-cp63.log
boot-expanded-cp63 input 1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44 sim 67b2f0d90ac287fda661c39c268a35d6fbe9f15a65b4754a9f84cdac1c30bf66
e9c21dc56ffbb70051fa7a0a3a7c1f4c1092be19289128d6f0a7b5ee66599160  boot-expanded-cp63.log
boot-stock-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim d6c79396704341e9d9f15f72fdf9f8a686875be10f13ab7069f2ff9d0a7e9629
17e8aae1ebcf2ac2622a99efbaee0549146b9d306d8e4d413787f0e535f01e80  boot-stock-rc63.log
boot-budget-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim bc3576893cb45a6bd3244c238c92479ba63a8cf45244763f74748a80693bb771
17e8aae1ebcf2ac2622a99efbaee0549146b9d306d8e4d413787f0e535f01e80  boot-budget-rc63.log
boot-expanded-rc63 input 73ba8f622363af12195bad82358e63959faa0e694ffbe10df2899e507c9555dd sim bc3576893cb45a6bd3244c238c92479ba63a8cf45244763f74748a80693bb771
17e8aae1ebcf2ac2622a99efbaee0549146b9d306d8e4d413787f0e535f01e80  boot-expanded-rc63.log
~~~
