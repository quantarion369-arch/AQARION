#!/usr/bin/env bash
set -u
set -o pipefail

cd /work || exit 1
command -v M2 >/dev/null 2>&1 || exit 127
M2 --version > macaulay2-version.txt 2>&1

overall=0

for field in QQ F2; do
    stem="check_n6_${field}"
    printf '\n=== N=6 FIELD=%s ===\n' "$field"

    M2 --script "${stem}.m2" 2>&1 | tee "${stem}.log"
    codes=("${PIPESTATUS[@]}")

    printf 'M2_RC=%s\nTEE_RC=%s\n' \
        "${codes[0]}" "${codes[1]}" \
        | tee "${stem}.returncodes.txt"

    if [ "${codes[0]}" -ne 0 ] || \
       [ "${codes[1]}" -ne 0 ]; then
        overall=1
    elif ! grep -Fq \
        "AQARION_N6_TWO_STAGE_AUDIT_PASS field=${field}" \
        "${stem}.log"
    then
        overall=1
    fi
done

exit "$overall"
