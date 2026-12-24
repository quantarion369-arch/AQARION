from collections import deque
from math import gcd
from hashlib import sha256
from pathlib import Path
import platform

def components(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)

    seen = bytearray(n)
    count = 0

    for start in range(n):
        if seen[start]:
            continue
        count += 1
        seen[start] = 1
        q = deque([start])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = 1
                    q.append(v)
    return count

def base_components(A, B, h, s, t):
    a, b = A*h, B*h
    edges = (
        ((s+k) % a, ((t+k) % b) % a)
        for k in range(b)
    )
    return components(a, edges)

def prefix_components(A, B, h, s, t, K):
    a, b = A*h, B*h
    edges = []
    for k in range(K+1):
        edges.append((k % a, a + k % b))
        edges.append(((s+k) % a, a + (t+k) % b))
    return components(a+b, edges)

def bfs_depth(A, B, h, s, t):
    final_K = h*A*B - 1
    final_c = prefix_components(A, B, h, s, t, final_K)

    lo, hi = 0, final_K
    while lo < hi:
        mid = (lo+hi)//2
        c = prefix_components(A, B, h, s, t, mid)
        if c == final_c:
            hi = mid
        else:
            lo = mid+1

    return lo, final_c

def parameters():
    for h in (4, 8, 16, 32):
        for A in range(1, 16):
            for B in range(A+1, 20):
                if gcd(A, B) != 1:
                    continue
                divisors = [
                    d for d in range(1, A+1)
                    if A % d == 0 and gcd(d, h) == 1
                ]
                mh = max(divisors)
                if B >= 2*A-mh:
                    continue
                d = 2*A-B
                s = 2*d
                t = 2*A+(h//2-1)*B
                yield A, B, h, s, t

def main():
    cases = bad = 0
    for A, B, h, s, t in parameters():
        cases += 1
        predicted = 2*A+B*(h-1)-2

        base = base_components(A, B, h, s, t)
        depth, final_c = bfs_depth(A, B, h, s, t)

        # Check the exact transition, not just the returned index.
        before = prefix_components(A, B, h, s, t, predicted-1)
        at = prefix_components(A, B, h, s, t, predicted)

        ok = (
            gcd(h, t-s) == 1
            and base == 2*A-B
            and depth == predicted
            and before > final_c
            and at == final_c
        )

        if not ok:
            bad += 1
            print("FAIL", (A, B, h, s, t),
                  "base", base, "expected_base", 2*A-B,
                  "depth", depth, "predicted", predicted,
                  "before", before, "at", at, "final", final_c)

    print("INDEPENDENT BFS:", "PASS" if bad == 0 else "FAIL")
    print("cases =", cases, "failures =", bad)
    print("method = adjacency-list BFS; binary-searched prefix connectivity")
    print("python =", platform.python_version())

if __name__ == "__main__":
    main()
