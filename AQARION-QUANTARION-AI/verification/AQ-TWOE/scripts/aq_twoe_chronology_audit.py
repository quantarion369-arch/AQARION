from collections import deque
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

def connected(n, edges, u, v):
    if u == v:
        return True
    adj = [[] for _ in range(n)]
    for x, y in edges:
        adj[x].append(y)
        adj[y].append(x)
    seen = bytearray(n)
    seen[u] = 1
    queue = deque([u])
    while queue:
        x = queue.popleft()
        for y in adj[x]:
            if y == v:
                return True
            if not seen[y]:
                seen[y] = 1
                queue.append(y)
    return False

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
    cases = checks = 0
    failures = 0
    first_failure = None

    for A, B, h, s, t, d in parameters():
        cases += 1
        a, b = A*h, B*h

        base = [
            ((s+k) % a, ((t+k) % b) % a)
            for k in range(b)
        ]
        lab, base_count = labels_of(a, base)

        first_edges = []
        first_graph_count = d
        for q in range(d-1):
            e1 = (lab[q % a], lab[(b+q) % a])
            e2 = (lab[(s+q) % a], lab[(s+b+q) % a])

            # The new first-family edge must be a genuine merger.
            before_count = labels_of(d, first_edges)[1]
            after_count = labels_of(d, first_edges + [e1])[1]
            first_merges = (
                e1[0] != e1[1]
                and after_count == before_count - 1
            )

            first_edges.append(e1)

            # Second-family edge must now be implied by this prefix.
            second_redundant = connected(d, first_edges, *e2)

            checks += 1
            if not first_merges or not second_redundant:
                failures += 1
                if first_failure is None:
                    first_failure = (
                        (A, B, h, s, t, d, q),
                        e1, e2, first_merges, second_redundant,
                        before_count, after_count
                    )

        if base_count != d:
            failures += 1
            if first_failure is None:
                first_failure = ("base-count", A, B, h, base_count, d)

    print("CHRONOLOGY AUDIT:", "PASS" if failures == 0 else "FAIL")
    print("parameter cases =", cases)
    print("index checks =", checks)
    print("failures =", failures)
    print("first failure =", first_failure)
    print("python =", platform.python_version())

if __name__ == "__main__":
    main()
