#!/usr/bin/env python3
# Independent cross-check of generator multidegrees: Hochster/Koszul-simplicial route vs the two resolution files.
# Uses only the ten generator degrees and the squarefree complex of M_4; never reads a differential.
# Usage: python3 degree_cross_check.py [F_json] [G_json]
import sys, json, itertools, collections
import numpy as np
n = 4
F_PATH = sys.argv[1] if len(sys.argv) > 1 else "../resolution_n4.json"
G_PATH = sys.argv[2] if len(sys.argv) > 2 else "AQARION-complete-complex-20261114T163933580791Z.json"
def rank_mod(M, p):
    M = M.copy() % p; r = 0; rows, cols = M.shape
    for c in range(cols):
        if r >= rows: break
        nz = np.nonzero(M[r:, c])[0]
        if len(nz) == 0: continue
        q = r + nz[0]
        if q != r: M[[r, q]] = M[[q, r]]
        if p > 2: M[r] = (M[r] * pow(int(M[r, c]), p - 2, p)) % p
        col = M[:, c].copy(); col[r] = 0
        idx = np.nonzero(col)[0]
        if len(idx): M[idx] = (M[idx] - np.outer(col[idx], M[r])) % p
        r += 1
    return r
def induced(SE, SB):
    faces = []
    for r in range(0, min(len(SE), n - 2) + 1):
        for FE in itertools.combinations(SE, r):
            faces.append(FE)
            for i in SB:
                if i not in FE: faces.append(FE + (n + i,))
    return faces
def red_hom(faces, p):
    by = collections.defaultdict(list)
    for f in faces: by[len(f) - 1].append(tuple(sorted(f)))
    maxd = max(by); idx = {d: {f: i for i, f in enumerate(by[d])} for d in by}
    ranks = {-1: 0, maxd + 1: 0}
    for d in range(0, maxd + 1):
        M = np.zeros((len(by[d - 1]), len(by[d])), dtype=np.int64)
        for f, ci in idx[d].items():
            for k in range(len(f)): M[idx[d - 1][f[:k] + f[k + 1:]], ci] = (1 if k % 2 == 0 else p - 1)
        ranks[d] = rank_mod(M, p)
    return {d: len(by[d]) - ranks[d] - ranks.get(d + 1, 0) for d in range(-1, maxd + 1) if len(by[d]) - ranks[d] - ranks.get(d + 1, 0)}
expected = {}
for p in (2, 32003):
    tab = collections.Counter()
    for mE in range(1 << n):
        SE = tuple(i for i in range(n) if mE >> i & 1)
        for mB in range(1 << n):
            SB = tuple(i for i in range(n) if mB >> i & 1)
            H = red_hom(induced(SE, SB), p)
            if not H: continue
            b = [0] * (n + 1)
            for i in SE: b[i] += 1
            for j in SB:
                for t in range(n):
                    if t != j: b[t] += 1
                b[n] += 1
            for d, h in H.items(): tab[(len(SE) + len(SB) - d - 1, tuple(b))] += h
    expected[p] = dict(tab)
ok = expected[2] == expected[32003]
print("Hochster table identical over F_2 and F_32003:", ok)
exp = expected[32003]
per = collections.Counter(i for (i, b) in exp)
print("distinct multidegrees per homological degree:", [per[i] for i in range(6)], "sum", sum(per.values()), "| Betti totals:", [sum(h for (i, b), h in exp.items() if i == k) for k in range(6)])
def compare(name, lists):
    global ok
    got = collections.Counter()
    for i, lst in enumerate(lists):
        for dg in lst: got[(i, tuple(dg))] += 1
    miss = {k: (exp.get(k, 0), got.get(k, 0)) for k in set(exp) | set(got) if exp.get(k, 0) != got.get(k, 0)}
    print(name, "generator degrees vs Hochster table:", "MATCH" if not miss else "MISMATCH %d entries, first: %s" % (len(miss), sorted(miss.items())[:3]))
    ok &= not miss
try:
    J = json.load(open(F_PATH)); compare("F (resolution_n4.json)", [[g[0] for g in J["gens"][i]] for i in range(6)])
except Exception as e:
    print("F file not compared:", repr(e)); ok = False
try:
    K = json.load(open(G_PATH)); compare("G (frozen export)", [K["module_semigroup_shifts"][i] for i in range(6)])
except Exception as e:
    print("G file not compared:", repr(e)); ok = False
print("ALL PASS" if ok else "NOT ALL PASS")
