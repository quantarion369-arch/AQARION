from math import gcd
from collections import Counter, defaultdict, deque
from hashlib import sha256
from pathlib import Path

H_VALUES = (4, 8, 16, 32)
A_MAX = 28

def admissible():
    for h in H_VALUES:
        for A in range(2, A_MAX + 1):
            m_h = max(
                e for e in range(1, A + 1)
                if A % e == 0 and gcd(e, h) == 1
            )
            for B in range(A + 1, 2 * A - m_h):
                if gcd(A, B) != 1:
                    continue
                d = 2 * A - B
                if d <= m_h or gcd(h, d) != 1:
                    continue
                yield A, B, h, d

def build(A, B, h, d):
    a = A * h
    b = B * h
    s = 2 * d
    t = 2 * A + (h // 2 - 1) * B

    adj = [[] for _ in range(a)]
    edges = []

    for k in range(b):
        x = (s + k) % a
        y = ((t + k) % b) % a
        edges.append((x, y, k))
        adj[x].append((y, k))
        adj[y].append((x, k))

    return a, b, s, t, edges, adj

def components(adj):
    n = len(adj)
    comp_of = [-1] * n
    groups = []

    for start in range(n):
        if comp_of[start] != -1:
            continue

        cid = len(groups)
        comp_of[start] = cid
        queue = deque([start])
        vertices = []

        while queue:
            u = queue.popleft()
            vertices.append(u)

            for v, _ in adj[u]:
                if comp_of[v] == -1:
                    comp_of[v] = cid
                    queue.append(v)

        groups.append(sorted(vertices))

    return comp_of, groups

def describe(A, B, h, d, verbose=False):
    a, b, s, t, edges, adj = build(A, B, h, d)
    comp_of, groups = components(adj)

    records = []
    pair_failures = 0
    edge_failures = 0

    for cid, vertices in enumerate(groups):
        residues = sorted({v % d for v in vertices})

        # For each residue r, record the quotient coordinate j
        # in v = r + d*j.
        coordinates = {}
        for r in residues:
            coordinates[r] = sorted(
                v // d for v in vertices if v % d == r
            )

        edge_ids = [
            k for x, y, k in edges
            if comp_of[x] == cid
        ]

        degree_hist = Counter(len(adj[v]) for v in vertices)
        v_count = len(vertices)
        e_count = len(edge_ids)
        cycle_rank = e_count - v_count + 1

        expected = {
            residues[0],
            (residues[0] + (a % d)) % d
        } if residues else set()

        # A component should occupy precisely one adjacent
        # residue pair under addition by a modulo d.
        if len(residues) != 2 or set(residues) != expected:
            pair_failures += 1

        for k in edge_ids:
            x, y, _ = edges[k]
            if comp_of[x] != cid or comp_of[y] != cid:
                edge_failures += 1

        record = {
            "residues": tuple(residues),
            "vertices": v_count,
            "edges": e_count,
            "cycle_rank": cycle_rank,
            "degrees": tuple(sorted(degree_hist.items())),
            "coordinates": coordinates,
            "edge_ids": edge_ids,
        }
        records.append(record)

    if len(groups) != d:
        pair_failures += 1

    if verbose:
        print()
        print("=" * 72)
        print("PARAMETERS", (A, B, h, d))
        print("a,b,s,t =", a, b, s, t)
        print("components =", len(groups), "expected d =", d)
        print("total vertices =", a, "total edges =", len(edges))
        print("residue-pair failures =", pair_failures)
        print("edge consistency failures =", edge_failures)

        for i, rec in enumerate(records):
            print(
                "C", i,
                "residues=", rec["residues"],
                "v=", rec["vertices"],
                "e=", rec["edges"],
                "cycle_rank=", rec["cycle_rank"],
                "degrees=", rec["degrees"],
            )
            print("  coordinates =", rec["coordinates"])
            print("  edge-index range =",
                  (min(rec["edge_ids"]), max(rec["edge_ids"]))
                  if rec["edge_ids"] else None)
            print("  edge indices =", rec["edge_ids"])

    return records, pair_failures, edge_failures

def main():
    cases = list(admissible())
    print("AQ TWOE COMPONENT STRUCTURE AUDIT")
    print("parameter cases =", len(cases))

    component_profiles = Counter()
    degree_profiles = Counter()
    cycle_ranks = Counter()
    vertex_edge_pairs = Counter()
    residue_pair_sizes = Counter()
    failures = 0

    for A, B, h, d in cases:
        records, pf, ef = describe(A, B, h, d)
        failures += pf + ef

        for rec in records:
            component_profiles[
                (rec["vertices"], rec["edges"], rec["cycle_rank"])
            ] += 1
            degree_profiles[rec["degrees"]] += 1
            cycle_ranks[rec["cycle_rank"]] += 1
            vertex_edge_pairs[
                (rec["vertices"], rec["edges"])
            ] += 1
            residue_pair_sizes[
                (rec["residues"], rec["vertices"])
            ] += 1

    print()
    print("GLOBAL COMPONENT PROFILE COUNTS")
    for key, count in sorted(component_profiles.items()):
        print(key, "=>", count)

    print()
    print("GLOBAL CYCLE-RANK COUNTS")
    for key, count in sorted(cycle_ranks.items()):
        print(key, "=>", count)

    print()
    print("GLOBAL DEGREE-PROFILE COUNTS")
    for key, count in degree_profiles.most_common(20):
        print(key, "=>", count)

    print()
    print("GLOBAL (VERTICES, EDGES) COUNTS")
    for key, count in sorted(vertex_edge_pairs.items()):
        print(key, "=>", count)

    print()
    print("SAMPLE COMPONENT COORDINATES")
    for target in ((4, 5, 4, 3), (8, 9, 4, 7)):
        if target in cases:
            describe(*target, verbose=True)
        else:
            print("sample not admissible:", target)

    print()
    print("TOTAL COMPONENTS =", sum(cycle_ranks.values()))
    print("TOTAL FAILURES =", failures)
    print("AUDIT STATUS =", "PASS" if failures == 0 else "FAIL")

if __name__ == "__main__":
    main()
