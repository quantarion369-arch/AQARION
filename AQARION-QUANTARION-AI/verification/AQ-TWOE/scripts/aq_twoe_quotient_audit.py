from collections import deque, Counter
from math import gcd
from hashlib import sha256
from pathlib import Path
import platform

def component_labels(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)

    labels = [-1] * n
    count = 0

    for start in range(n):
        if labels[start] != -1:
            continue
        labels[start] = count
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if labels[v] == -1:
                    labels[v] = count
                    queue.append(v)
        count += 1

    return labels, count

def quotient_count(n, edges):
    return component_labels(n, edges)[1]

def parameters():
    for h in (4, 8, 16, 32):
        for A in range(1, 16):
            for B in range(A+1, 20):
                if gcd(A, B) != 1:
                    continue
                mh = max(
                    d for d in range(1, A+1)
                    if A % d == 0 and gcd(d, h) == 1
                )
                if B >= 2*A-mh:
                    continue
                d = 2*A-B
                s = 2*d
                t = 2*A+(h//2-1)*B
                yield A, B, h, s, t, d

def main():
    cases = failures = 0
    merge_patterns = Counter()
    first_case = None

    for A, B, h, s, t, d in parameters():
        cases += 1
        a, b = A*h, B*h

        base_edges = [
            ((s+k) % a, ((t+k) % b) % a)
            for k in range(b)
        ]
        labels, base_count = component_labels(a, base_edges)

        quotient_edges = []
        before_last = None
        productive = [0, 0]
        trace = []

        for q in range(d-1):
            c0 = quotient_count(d, quotient_edges)

            e1 = (labels[q % a], labels[(b+q) % a])
            quotient_edges.append(e1)
            c1 = quotient_count(d, quotient_edges)
            if c1 < c0:
                productive[0] += 1

            e2 = (labels[(s+q) % a],
                  labels[(s+b+q) % a])
            quotient_edges.append(e2)
            c2 = quotient_count(d, quotient_edges)
            if c2 < c1:
                productive[1] += 1

            trace.append((q, c0, c1, c2))

            if q == d-3:
                before_last = c2

        final_count = quotient_count(d, quotient_edges)
        pattern = tuple(productive)
        merge_patterns[pattern] += 1

        ok = (
            base_count == d
            and before_last is not None
            and before_last > 1
            and final_count == 1
        )

        if not ok:
            failures += 1
            print("FAIL", (A, B, h, s, t, d),
                  "base", base_count,
                  "before_last", before_last,
                  "final", final_count,
                  "productive", pattern)

        if first_case is None:
            first_case = (
                (A, B, h, s, t, d),
                base_count, trace, final_count
            )

    print("QUOTIENT AUDIT:", "PASS" if failures == 0 else "FAIL")
    print("cases =", cases, "failures =", failures)
    print("productive merges (family 1, family 2):")
    for pattern, count in sorted(merge_patterns.items()):
        print(" ", pattern, ":", count)

    if first_case:
        params, base, trace, final = first_case
        print("REPRESENTATIVE =", params)
        print("base components =", base, "final components =", final)
        print("q, before, after-family-1, after-family-2:")
        for row in trace:
            print(" ", row)

    print("python =", platform.python_version())

if __name__ == "__main__":
    main()
