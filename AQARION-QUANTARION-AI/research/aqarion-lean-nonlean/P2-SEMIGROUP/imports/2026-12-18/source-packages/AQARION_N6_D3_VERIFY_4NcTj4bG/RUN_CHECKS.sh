#!/usr/bin/env bash
set -u
set -o pipefail
cd /work || exit 1
command -v M2 >/dev/null 2>&1 || exit 127
M2 --version > macaulay2-version.txt 2>&1 || exit 1
overall=0

for field in QQ F2; do
    printf '\n=== FIELD=%s ===\n' "$field"
    M2 --script "check_${field}.m2" 2>&1 | tee "check_${field}.log"
    codes=("${PIPESTATUS[@]}")
    printf 'M2_RC=%s\nTEE_RC=%s\n' \
        "${codes[0]}" "${codes[1]}" > "check_${field}.returncodes.txt"

    if [ "${codes[0]}" -ne 0 ] || [ "${codes[1]}" -ne 0 ]; then
        overall=1
    elif ! grep -Fq \
        "AQARION_EXPLICIT_D3_AUDIT_PASS n=6 field=$field" \
        "check_${field}.log"
    then
        overall=1
    fi
done
exit "$overall"
