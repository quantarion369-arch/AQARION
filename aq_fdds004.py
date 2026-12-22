#!/usr/bin/env python3

from itertools import product
from aq_fdds003 import (
    partitions,
    analyze_one,
    stable_partition,
    canonicalize,
)


def direct_itinerary_partition(labels, T, horizon):
    n = len(T)
    signatures = []

    for x in range(n):
        state = x
        itinerary = []

        for _ in range(horizon + 1):
            itinerary.append(labels[state])
            state = T[state]

        signatures.append(tuple(itinerary))

    return canonicalize(signatures)


def audit(n):
    count = 0

    for T in product(range(n), repeat=n):
        for labels in partitions(n):
            stable, depth = stable_partition(labels, T)

            direct = direct_itinerary_partition(
                labels, T, depth
            )

            if stable != direct:
                raise AssertionError(
                    f"ORACLE MISMATCH: T={T}, "
                    f"labels={labels}, depth={depth}, "
                    f"stable={stable}, direct={direct}"
                )

            count += 1

    return count


if __name__ == "__main__":
    for n in range(1, 5):
        count = audit(n)
        print(f"N={n} DIRECT_ORACLE_PASS systems={count}")

    print("AQARION_AQ_FDDS_004_STATUS: PASS")
