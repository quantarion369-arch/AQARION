# Phase 7 correction import 2026-12-31

Governance: FROZEN / EXACT / NO PROMOTION. C4 BLOCKED. Publication BLOCKED. Lean OPEN. promotable=false.

Correction: earlier hardcoded paths did not match the Family 3 serialization-fix directory exactly. Phase 7 used exact git porcelain path strings, walked that exact directory including ignored generation.log, rediscovered 10 untracked evidence logs, and force-added only those explicit files.

Excluded: less-help junk file at AQARION root; nested AQ-FDDS-003 and AQARION-PUBLIC-IMPORT clones whose heads are already ancestors of AQARION main.

| destination | bytes | sha256 |
| --- | ---: | --- |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/EXACT-COMMAND.txt | 242 | 640208ea4cf39caf0016fca83141a6fd3cb243aaa078624198827cb4b15a5edd |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/FINAL-REPORT.json | 695 | 16be130e0a82254ca7dcba0a75a07b273189c33fbdefd5647eb0c2adfd97c65f |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/INPUT-PROVENANCE.json | 577 | 20671eca054096fcda5da56baf957b5165c9edbda119acf4101648c707667e28 |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/RUN_CHECKS.sh | 817 | 6f7265d5778fc2adb63a6e6970f3f205e6d1d1bc49f4214a6b4cc6732bda6d6e |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/SHA256SUMS | 1497 | 022b1c9265aadeb29e6b2919d979169c8cc38dbe283ff0962e509e130764e22e |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/SHA256SUMS.repaired | 1178 | 67f990d9561dd6ac2a9ca67d92beaaaf79024282605e199fcf12091ab4d38d7f |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/execution-returncodes.txt | 21 | dcff0ced2481d32b540ffc13e30b4f46390ab9b69fd4d71df59946756f2b4f94 |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/fam3_7.m2 | 5106 | 03a274bed06fe2c0dd4a09eef3866ee21cdaa6fbc84ce5d2134252a8d9e7d1f5 |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/fam3_7.returncodes.txt | 28 | 591aaf34cae1bb090c32ee7fc0b0517e25d9eae6ed4aa6b32cbde4f32c1e691c |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/fam3_8.m2 | 6723 | 646fce45fa6790c7faefa2a7478f2a62ab6bb44ee7d4625f118766d81daef572 |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/fam3_8.returncodes.txt | 28 | 591aaf34cae1bb090c32ee7fc0b0517e25d9eae6ed4aa6b32cbde4f32c1e691c |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/fam_6_original.m2 | 531 | e96c9682465520aa8e3c2686d60f2fb7a5ba7167c5b600512aa591d5ad2b6332 |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/generate.py | 4117 | ab92c264132321a708e7114451e6daa95fcaad352e5eac8c0ad2034e361feb4c |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/generation.log | 293 | 33349d27a035423dc9bd72acd54c3d699659a02d8619653678efb4c819d9c9a6 |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/macaulay2-version.txt | 8 | e5c91c65ce47e88f971c5a28a59bf60e09c4a0caca9501693d34d366094145a2 |
| AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19/serialization_probe.m2 | 185 | 69e150b878942c2806971ad6d4a2f164ab2faa538a6685c3083f916e09688e6d |
| AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/01-rational-homology/macaulay2-homology.log | 592 | 7809cf6e4e034086cbcbdf15fe400a0f1769dc31cd78cc21d5305e21c1d309f6 |
| AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/02-integer-homology/macaulay2-ZZ-homology.log | 618 | 5f39bdc3c5e4c4652ac638178af3b3d6cbe79c9d256e70e7935469614b673788 |
| AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/02-integer-homology/prior-macaulay2-char2.log | 564 | 30e13e749eeeb4f7e25a2f3da36b11543e758322ce14797d2f67f8b82db12ae4 |
| AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/02-integer-homology/prior-macaulay2-char3.log | 573 | 2e88ba8d99fe6905cd24d7afb58a4f4aec51dc019c0dd592f00708a4672e3cad |
| AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/03-integral-endpoint/endpoint-elimination.log | 925 | c1b7ef884474a87d24b46c7613c661cd3f4b6eb78985f3d21b9aab23ade5f84b |
| AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/02-semigroup-structure/01-normaliz/normaliz-run.log | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/02-semigroup-structure/02-gorenstein-hilbert/macaulay2-hilbert.log | 598 | cec1e7c1db8d5005a66374784cdf4e7a81dae0c2c6078b0e59623125fdb98a46 |
| AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/02-semigroup-structure/02-gorenstein-hilbert/normaliz-gorenstein.log | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/03-family-finite-case/n4-QQ-corrected/syzgen_n4_QQ_triple_fixed.log | 98 | dce17a015d832fa908f95677983fcf943b33adf50e4e6752cee6373e2469a933 |
| AQARION-QUANTARION-AI/research/yang-mills-audit/run-receipts/2026-11-14/20261114T210805.943855Z/dependency-cache.log | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
