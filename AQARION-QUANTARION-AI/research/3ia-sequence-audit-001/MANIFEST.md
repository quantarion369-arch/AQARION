# AQARION Sequence Investigation

Manifest date: 2026-12-22
Sequence: (8, 13, 8, 5, 13, 8)

## Experiment status

| Experiment | Status |
|---|---|
| EXP-001 | PASS — original assertions |
| EXP-002 | PASS — corrected script; preserve initial failed attempt |
| EXP-003 | PASS — corrected prime-value ordering assertion |
| EXP-004 | PASS — prime-mask enumeration |
| EXP-005 | PASS — modular Fibonacci properties |
| EXP-006 | PASS — corrected full-distribution assertions |

## File inventory

| Experiment | File | SHA-256 |
|---|---|---|
| EXP-001 | `EXP-001/exp001.out` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| EXP-001 | `EXP-001/exp001.py` | `29a26a473f305f29d45c761a53191b6bc07f17d9c3adda888f2d2f0f9feb0848` |
| EXP-002 | `EXP-002/exp002.out` | `cd0211957f1c2e89b6a10fb830540dd815b7fe141d7dbe0c4fdf97e7df52271b` |
| EXP-002 | `EXP-002/exp002.py` | `9f8c251cec34d940f7b8f948e254f6529f685805073290f455d85f2b60193280` |
| EXP-002 | `EXP-002/exp002_corrected.out` | `cd0211957f1c2e89b6a10fb830540dd815b7fe141d7dbe0c4fdf97e7df52271b` |
| EXP-003 | `EXP-003/exp003.out` | `d9e57c2f22827d17a26653c8b0cc37ffb3ded492e21d94a08825bb7e734eb6f9` |
| EXP-003 | `EXP-003/exp003.py` | `3adeeebc7ab6e21d157c82a9b6e0ce8a024e721c929dd90ecf1f46305ee280d6` |
| EXP-003 | `EXP-003/exp003_corrected.out` | `f7d3a5f2a3a63d34fd55cf7c6b5f972f90491731376264f731ddfa09c35c3d39` |
| EXP-004 | `EXP-004/exp004.out` | `5aa88f926ff76345dd5a2751b7ed98516ab2704cfbf573caa11c83cee60555f7` |
| EXP-004 | `EXP-004/exp004.py` | `76299829859877cf72c202a6ba5570c1b9eae3ee9a500082f3577157b662e3d7` |
| EXP-005 | `EXP-005/exp005.out` | `b1f85dd04daba68d23d5e1cd34adb132cd6cb69864bfb4095c8ff760b388210e` |
| EXP-005 | `EXP-005/exp005.py` | `9c143ce24b814559270a9ad01e12533419871aca9bec6f1b184375dfd722d0ca` |
| EXP-006 | `EXP-006/exp006.out` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| EXP-006 | `EXP-006/exp006.py` | `35e9ad134821a4674f3b895270f39afddf485ccb88f63d36a66a84ed40c4e23c` |
| EXP-006 | `EXP-006/exp006_corrected.out` | `92028a6c37d108f10816a20eb25dc62e004a3a4c46dbaa1832ecd14e7bf1cf3b` |

## EXP-006 authoritative receipt

Passing script SHA-256:
`35e9ad134821a4674f3b895270f39afddf485ccb88f63d36a66a84ed40c4e23c`

Passing output SHA-256:
`92028a6c37d108f10816a20eb25dc62e004a3a4c46dbaa1832ecd14e7bf1cf3b`

## Scientific limitations

- The alphabet and several statistics were selected after observing the sequence.
- Exact combinatorial frequencies are descriptive conditional comparisons, not
  discovery-level significance estimates.
- The prime mask, Fibonacci-index sum, and modular properties are not independent
  discoveries.
- Moduli 31, 37, and 55 yield the same EXP-006 statistic because no modular
  wrap-around occurs for the observed values.
- EXP-006 modulo 13 reaches the maximum energy, tied by 6 of 60 arrangements.
- EXP-001 through EXP-006 do not establish a physical signal, astronomical
  origin, transmitter, or intentional encoding.
- Failed runs must remain identifiable as failed attempts and must not be
  substituted for corrected passing artifacts.

## Reproducibility

`SHA256SUMS.txt` contains the SHA-256 digest of each inventoried experiment file.
The manifest and checksum file are generated separately and are not self-hashed.

