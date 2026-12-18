#!/usr/bin/env bash
set -u
set -o pipefail
cd /work || exit 1

for cmd in M2 timeout; do
    command -v "$cmd" >/dev/null 2>&1 || {
        echo "STOP: missing $cmd inside aqarion-m2"
        exit 127
    }
done

M2 --version > macaulay2-version.txt 2>&1 || exit 1
overall=0

for n in 7 8; do
    printf '\n=== FAMILY THIRD STAGE: n=%s ===\n' "$n"
    timeout 3000 M2 --script "fam3_${n}.m2" \
        2>&1 | tee "fam3_${n}.log"

    codes=("${PIPESTATUS[@]}")
    printf 'M2_OR_TIMEOUT_RC=%s\nTEE_RC=%s\n' \
        "${codes[0]}" "${codes[1]}" \
        > "fam3_${n}.returncodes.txt"

    if [ "${codes[0]}" -ne 0 ] || [ "${codes[1]}" -ne 0 ]; then
        overall=1
    elif ! grep -Fq \
        "FAMILY3_COMPUTATION_COMPLETED n=$n" \
        "fam3_${n}.log"
    then
        overall=1
    fi
done

exit "$overall"
