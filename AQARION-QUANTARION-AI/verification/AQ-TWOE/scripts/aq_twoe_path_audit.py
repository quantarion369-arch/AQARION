from collections import deque, Counter
from math import gcd
import platform

def labels_of(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    labels = [-1]*n
    count = 0
    for start in range(n):
        if labels[start] >= 0:
            continue
        labels[start] = count
        q = deque([start])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if labels[v] < 0:
                    labels[v] = count
                    q.append(v)
        count += 1
    return labels, count

def parameters():
    for h in (4, 8, 16, 32):
        for A in range(1, 16):
            for B in range(A+1, 20):
                if gcd(A, B) != 1:
                    continue
                mh = max(
                    x for x in range(1, A+1)
                    if A % x == 0 and gcd(x, h) == 1
                )
                if B >= 2*A-mh:
                    continue
                d = 2*A-B
                s = 2*d
                t = 2*A+(h//2-1)*B
                yield A, B, h, s, t, d

def main():
    cases = failures = 0
    degree_profiles = Counter()
    examples = []

    for A, B, h, s, t, d in parameters():
        cases += 1
        a, b = A*h, B*h
        base = [
            ((s+k) % a, ((t+k) % b) % a)
            for k in range(b)
        ]
        lab, base_count = labels_of(a, base)

        edges = [
            (lab[q % a], lab[(b+q) % a])
            for q in range(d-1)
        ]

        adj = [[] for _ in range(d)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)

        degrees = tuple(sorted(map(len, adj)))
        degree_profiles[degrees] += 1

        endpoints = [v for v in range(d) if len(adj[v]) == 1]
        path = False
        order = []

        if len(endpoints) == 2 and all(len(x) <= 2 for x in adj):
            prev, cur = -1, endpoints[0]
            while True:
                order.append(cur)
                nxt = [v for v in adj[cur] if v != prev]
                if not nxt:
                    break
                prev, cur = cur, nxt[0]
            path = len(order) == d and order[-1] == endpoints[1]

        ok = (
            base_count == d
            and len(edges) == d-1
            and path
        )

        if not ok:
            failures += 1
            print("FAIL", (A, B, h, s, t, d),
                  "base", base_count,
                  "edges", edges,
                  "degrees", degrees,
                  "path_order", order)
        elif len(examples) < 3:
            examples.append(((A, B, h, d), order))

    print("PATH AUDIT:", "PASS" if failures == 0 else "FAIL")
    print("cases =", cases, "failures =", failures)
    print("degree profiles =", dict(degree_profiles))
    print("representative path orders:")
    for item in examples:
        print(" ", item)
    print("python =", platform.python_version())

if __name__ == "__main__":
    main()
