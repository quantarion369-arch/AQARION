from math import gcd
from collections import Counter, defaultdict, deque
from hashlib import sha256

H_VALUES = (4, 8, 16, 32)
A_MAX = 28

def cases():
    for h in H_VALUES:
        for A in range(2, A_MAX + 1):
            mh = max(
                e for e in range(1, A + 1)
                if A % e == 0 and gcd(e, h) == 1
            )
            for B in range(A + 1, 2*A - mh):
                if gcd(A, B) != 1:
                    continue
                d = 2*A-B
                if d <= mh or gcd(h,d) != 1:
                    continue
                yield A,B,h,d

def analyze(A,B,h,d):
    a,b = A*h,B*h
    s = 2*d
    t = 2*A+(h//2-1)*B

    adj = [[] for _ in range(a)]
    edges = []

    for k in range(b):
        x = (s+k)%a
        y = ((t+k)%b)%a
        edges.append((x,y,k))
        adj[x].append((y,k))
        adj[y].append((x,k))

    seen = set()
    records = []
    residue_fail = 0

    for start in range(a):
        if start in seen:
            continue
        todo = [start]
        seen.add(start)
        verts = []

        while todo:
            u = todo.pop()
            verts.append(u)
            for v,_ in adj[u]:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)

        verts.sort()
        residues = sorted({v%d for v in verts})

        if len(residues) != 2:
            residue_fail += 1
            continue

        r1,r2 = residues
        delta = a%d
        if (r2-r1)%d not in (delta,(-delta)%d):
            residue_fail += 1

        rows = {}
        for r in residues:
            row = sorted(v//d for v in verts if v%d == r)
            degs = [len(adj[r+d*j]) for j in row]
            rows[r] = (row,degs)

        vcount = len(verts)
        edge_ids = [
            k for x,y,k in edges
            if x in set(verts)
        ]
        ecount = len(edge_ids)
        beta = ecount-vcount+1

        records.append((residues,rows,vcount,ecount,beta))

    return records,residue_fail

def main():
    total_cases = 0
    total_components = 0
    residue_failures = 0
    profiles = Counter()
    row_patterns = Counter()
    cycle_ranks = Counter()

    examples = []

    for A,B,h,d in cases():
        total_cases += 1
        records,rf = analyze(A,B,h,d)
        residue_failures += rf

        for residues,rows,v,e,beta in records:
            total_components += 1
            profiles[(v,e,beta)] += 1
            cycle_ranks[beta] += 1

            row_shapes = []
            for r,(coords,degs) in sorted(rows.items()):
                contiguous = (
                    coords == list(range(coords[0],coords[-1]+1))
                )
                row_shapes.append((
                    len(coords), coords[0], coords[-1],
                    contiguous, tuple(Counter(degs).items())
                ))

            row_patterns[tuple(row_shapes)] += 1

            if len(examples)<8:
                examples.append(
                    ((A,B,h,d),residues,rows,v,e,beta)
                )

    print("AQ TWOE TWO-ROW AUDIT")
    print("cases =",total_cases)
    print("components =",total_components)
    print("residue failures =",residue_failures)

    print("\nCYCLE RANKS")
    for k,v in sorted(cycle_ranks.items()):
        print(k,v)

    print("\nMOST COMMON COMPONENT PROFILES")
    for k,v in profiles.most_common(20):
        print(k,v)

    print("\nMOST COMMON TWO-ROW SHAPES")
    for k,v in row_patterns.most_common(20):
        print(k,v)

    print("\nEXAMPLES")
    for item in examples:
        print(item)

    print("\nSTATUS =", "PASS" if residue_failures==0 else "CHECK")

if __name__=="__main__":
    main()
