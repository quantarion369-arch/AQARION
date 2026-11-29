#!/usr/bin/env python3
# p2_family.py : AQARION P2 family (n>=3), pure stdlib, Termux safe, read-only.
# usage: python3 -u p2_family.py N [nonfree|full|both]
import sys, time, hashlib
from itertools import combinations, product, combinations_with_replacement
from fractions import Fraction
from math import gcd, lcm, comb, factorial
from collections import defaultdict, Counter

n = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else "nonfree"
assert n >= 3
T0 = time.time()
def log(*a): print(*a, flush=True)
d = n + 1
def e(i): return tuple(1 if j == i else 0 for j in range(d))
kap = tuple([1] * d)
A = tuple(-x for x in e(n)); E = [e(i) for i in range(n)]
B = [tuple(k - x for k, x in zip(kap, e(i))) for i in range(n)]
C = tuple(k + x for k, x in zip(kap, e(n)))
V = [A] + E + B + [C]; m = len(V)
WT = [1] * (n + 1) + [n - 2] * (n + 1)
log("n =", n, "generators =", m, "dim =", d, "weights =", sorted(set(WT)))

def dsum(*vs): return tuple(sum(v[c] for v in vs) for c in range(d))
rel = True
for i in range(n):
    rel &= dsum(A, B[i]) == dsum(*[E[j] for j in range(n) if j != i])
    rel &= dsum(E[i], B[i]) == dsum(A, C)
    for j in range(i + 1, n):
        rel &= dsum(B[i], B[j]) == dsum(C, *[E[k] for k in range(n) if k not in (i, j)])
rel &= dsum(A, A, C) == dsum(*E)
log("relations hold:", rel)

def normal_vec(rows):
    M = [[Fraction(x) for x in r] for r in rows]; piv = []; r = 0
    for c in range(d):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]; M[r] = [x / M[r][c] for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]; M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    if r != d - 1: return None
    free = [c for c in range(d) if c not in piv][0]
    nv = [Fraction(0)] * d; nv[free] = Fraction(1)
    for i, c in enumerate(piv): nv[c] = -M[i][free]
    L = 1
    for x in nv: L = lcm(L, x.denominator)
    nv = [int(x * L) for x in nv]; g = 0
    for x in nv: g = gcd(g, abs(x))
    return tuple(x // g for x in nv)
FS = set()
for sub in combinations(range(m), d - 1):
    nv = normal_vec([V[i] for i in sub])
    if nv is None: continue
    vals = [sum(a * b for a, b in zip(nv, v)) for v in V]
    if all(x >= 0 for x in vals): FS.add(nv)
    elif all(x <= 0 for x in vals): FS.add(tuple(-x for x in nv))
F = [e(i) for i in range(n)] + [tuple(1 if j in (k, l) else (-1 if j == n else 0) for j in range(d))
                                for k in range(n) for l in range(k + 1, n)]
log("facets computed:", len(FS), "formula facets:", len(F), "SAME:", FS == set(F))
HV = [[sum(a * b for a, b in zip(f, v)) for v in V] for f in F]
CAP = d
log("heights in {0,1}:", all(0 <= x <= 1 for r in HV for x in r),
    "each facet has", set(sum(r) for r in HV), "generators at height 1; CAP =", CAP)
nf = len(F)
HM = [None] * (1 << m); HM[0] = tuple([0] * nf)
for x in range(1, 1 << m):
    lb = (x & -x).bit_length() - 1
    prev = HM[x & (x - 1)]
    HM[x] = tuple(prev[f] + HV[f][lb] for f in range(nf))
POP = [bin(x).count("1") for x in range(1 << m)]

def reduce(rows):
    rows = [dict(r) for r in rows]; cm = defaultdict(set)
    for i, r in enumerate(rows):
        for c in r: cm[c].add(i)
    alive = {i for i, r in enumerate(rows) if r}; rank = 0
    while alive:
        best = None
        for i in alive:
            for c, v in rows[i].items():
                if abs(v) == 1:
                    cost = len(rows[i]) * len(cm[c])
                    if best is None or cost < best[0]: best = (cost, i, c)
        if best is None: return rank, True
        _, i, c = best; p = rows[i][c]; piv = rows[i]
        for x in list(cm[c]):
            if x == i: continue
            f = rows[x][c] * p
            for cc, v in piv.items():
                nv = rows[x].get(cc, 0) - f * v
                if nv: rows[x][cc] = nv; cm[cc].add(x)
                else: rows[x].pop(cc, None); cm[cc].discard(x)
        for cc in piv: cm[cc].discard(i)
        rows[i] = {}; rank += 1
        alive = {x for x in alive if rows[x]}
    return rank, False

def faces_of(h):
    return [x for x in range(1 << m) if all(a <= b for a, b in zip(HM[x], h))]
def is_cone(fm):
    fs = set(fm)
    return any(all((x | (1 << i)) in fs for x in fm) for i in range(m))
def homology(fm):
    groups = defaultdict(list)
    for x in fm: groups[POP[x]].append(x)
    idx = {k: {x: i for i, x in enumerate(v)} for k, v in groups.items()}
    rk = {}; unres = False
    for k in range(1, m + 1):
        if not groups.get(k): rk[k] = 0; continue
        rows = []
        for Fm in groups[k]:
            pos = 0; row = {}
            for i in range(m):
                if Fm >> i & 1:
                    row[idx[k - 1][Fm ^ (1 << i)]] = 1 if pos % 2 == 0 else -1; pos += 1
            rows.append(row)
        r, u = reduce(rows); rk[k] = r; unres |= u
    return {i: len(groups.get(i, [])) - rk.get(i, 0) - rk.get(i + 1, 0) for i in range(m + 1)}, unres

def det_int(M):
    M = [[Fraction(x) for x in r] for r in M]; k = len(M); dd = Fraction(1)
    for c in range(k):
        p = next((i for i in range(c, k) if M[i][c] != 0), None)
        if p is None: return 0
        if p != c: M[c], M[p] = M[p], M[c]; dd = -dd
        dd *= M[c][c]
        for i in range(c + 1, k):
            f = M[i][c] / M[c][c]; M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return int(dd)
def bfs(W):
    Z = (0,) * d; S = {Z: 0}; byw = defaultdict(list); byw[0].append(Z)
    for w in range(W + 1):
        for b in byw[w]:
            for v, t in zip(V, WT):
                if w + t <= W:
                    nb = tuple(x + y for x, y in zip(b, v))
                    if nb not in S: S[nb] = w + t; byw[w + t].append(nb)
    return S
PHI = 0
subs = []
if n <= 5:
    for sub in combinations(range(m), d):
        D = abs(det_int([[V[i][c] for i in sub] for c in range(d)]))
        if D == 0: continue
        subs.append((sub, D)); PHI = max(PHI, sum(WT[i] for i in sub))
    S = bfs(PHI); bad = 0
    for sub, D in subs:
        if D == 1: continue
        for k in product(range(D), repeat=d):
            r = [sum(k[j] * V[sub[j]][c] for j in range(d)) for c in range(d)]
            if all(x % D == 0 for x in r):
                if tuple(x // D for x in r) not in S: bad += 1
    log("NORMALITY (parallelepiped check): subsets", len(subs), "max det",
        max(D for _, D in subs), "points outside S:", bad, "->", "NORMAL" if bad == 0 else "NOT NORMAL")
else:
    log("NORMALITY: skipped for n > 5 (cost)")

def perms_count(a):
    c = Counter(a); r = factorial(len(a))
    for v in c.values(): r //= factorial(v)
    return r
def nonfree_table():
    tab = defaultdict(int); tot = defaultdict(int); unres = 0; nreps = 0; nb = 0
    for a in combinations_with_replacement(range(CAP), n):
        pairs = [a[k] + a[l] for k in range(n) for l in range(k + 1, n)]
        lo = max(pairs) - (CAP - 1); hi = min(pairs)
        for an in range(lo, hi + 1):
            b = a + (an,)
            h = [sum(x * y for x, y in zip(f, b)) for f in F]
            if min(h) < 0 or max(h) > CAP - 1: continue
            nreps += 1; mult = perms_count(a); nb += mult
            fm = faces_of(h)
            if is_cone(fm): continue
            hh, u = homology(fm); unres += u
            w = sum(a) - an
            for i, v in hh.items():
                if v: tab[(i, w)] += v * mult; tot[i] += v * mult
    return tab, tot, unres, nreps, nb
if mode in ("nonfree", "both"):
    t1 = time.time()
    tab, tot, unres, nreps, nb = nonfree_table()
    log("NONFREE: orbit reps", nreps, "points", nb, "unresolved", unres, "time", round(time.time() - t1, 1))
    log("Betti by (degree,weight):", dict(sorted(tab.items())))
    log("totals by degree:", dict(sorted(tot.items())), "sum", sum(tot.values()),
        "alternating", sum((-1) ** i * v for i, v in tot.items()))
    c = n + 1; top = n * (n - 1)
    log("duality symmetric:", all(tab.get((i, w), 0) == tab.get((c - i, top - w), 0) for (i, w) in list(tab)),
        "top cell", tab.get((c, top)))
    P = defaultdict(int); P[(0, 0)] += 1
    P[(1, n - 1)] += 2 * n; P[(1, 2 * n - 4)] += comb(n, 2)
    P[(2, n)] += n - 1; P[(2, 2 * n - 3)] += 2 * n * (n - 1); P[(2, 3 * n - 6)] += 2 * comb(n, 3)
    P[(3, 2 * n - 2)] += n * (n - 2); P[(3, 3 * n - 5)] += n * (n - 1) * (n - 2); P[(3, 4 * n - 8)] += 3 * comb(n, 4)
    for (i, w), v in list(P.items()):
        if c - i > 3: P[(c - i, top - w)] += v
    bad = {k: (P.get(k, 0), tab.get(k, 0)) for k in set(P) | set(tab)
           if (k[0] <= 3 or k[0] >= c - 3) and P.get(k, 0) != tab.get(k, 0)}
    log("CELL FORMULA vs computed (degrees <=3 and >=codim-3):", "MATCH" if not bad else bad)
    if n <= 5:
        Wc = top + 6
        cnt = []
        for w in range(Wc + 1):
            t = 0
            for a in combinations_with_replacement(range(w + 1), n):
                if sum(a[-(n - 2):]) <= w: t += perms_count(a)
            cnt.append(t)
        N = list(cnt)
        for wt in WT: N = [N[i] - (N[i - wt] if i >= wt else 0) for i in range(len(N))]
        exp = [0] * (Wc + 1)
        for (i, w), v in tab.items(): exp[w] += (-1) ** i * v
        log("HILBERT NUMERATOR == alternating Betti sum through weight", Wc, ":", N == exp)
    else:
        log("HILBERT check skipped for n > 5")

if mode in ("full", "both"):
    if n > 4:
        log("FULL profile check skipped: weight bound too large for n > 4")
    else:
        t1 = time.time()
        WP = PHI * CAP if PHI else 0
        if not PHI:
            for sub in combinations(range(m), d):
                if det_int([[V[i][c] for i in sub] for c in range(d)]) != 0:
                    PHI = max(PHI, sum(WT[i] for i in sub))
            WP = PHI * CAP
        log("profile weight bound (Phi*CAP):", WP)
        seen = set(); lastnew = 0
        pairs_ix = [(k, l) for k in range(n) for l in range(k + 1, n)]
        comp = [[j for j in range(n) if j not in (k, l)] for (k, l) in pairs_ix]
        subsz = n - 2
        for w in range(WP + 1):
            newc = 0
            a = [0] * n
            def rec(i):
                global newc
                if i == n:
                    P = tuple(min(x, CAP) for x in a) + tuple(min(w - sum(a[j] for j in cj), CAP) for cj in comp)
                    if P not in seen: seen.add(P); newc += 1
                    return
                for v in range(w + 1):
                    a[i] = v
                    okk = True
                    if i >= subsz - 1:
                        for sset in combinations(range(i), subsz - 1):
                            if sum(a[j] for j in sset) + v > w: okk = False; break
                    if not okk: break
                    rec(i + 1)
                a[i] = 0
            rec(0)
            if newc: lastnew = w
            if w % 5 == 0 or w == WP: log("  w", w, "new", newc, "total", len(seen))
        log("PROFILES:", len(seen), "last weight with a new profile:", lastnew, "(bound", WP, ")")
        nonc = 0; nzp = 0; freenz = 0; unres = 0
        for P in seen:
            fm = [x for x in range(1 << m) if all(a_ <= b_ for a_, b_ in zip(HM[x], P))]
            if is_cone(fm): continue
            nonc += 1
            hh, u = homology(fm); unres += u
            if any(hh.values()):
                nzp += 1
                if max(P) >= CAP: freenz += 1
        log("non-cone profiles:", nonc, "with homology:", nzp, "with a free coordinate and homology:", freenz,
            "unresolved:", unres, "time", round(time.time() - t1, 1))
        log("COMPLETE-BETTI CERTIFICATE (needs NORMAL and free-coordinate homology 0 and unresolved 0):",
            freenz == 0 and unres == 0)
log("script sha256", hashlib.sha256(open(sys.argv[0], "rb").read()).hexdigest())
log("done in", round(time.time() - T0, 1), "s")
