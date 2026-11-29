import sys, itertools, time
from fractions import Fraction
GEN = [(0,0,0,0,-1),(1,0,0,0,0),(0,1,0,0,0),(0,0,1,0,0),(0,0,0,1,0),(0,1,1,1,1),(1,0,1,1,1),(1,1,0,1,1),(1,1,1,0,1),(1,1,1,1,2)]
GEN_W = [sum(g[:4]) - g[4] for g in GEN]
def in_S(a, k):
    if any(x < 0 for x in a):
        return False
    for i in range(4):
        for j in range(i + 1, 4):
            if a[i] + a[j] < k:
                return False
    return True
SUBS = []
for mask in range(1 << 10):
    sa = [0, 0, 0, 0]
    sk = 0
    sz = 0
    w = 0
    for i in range(10):
        if mask >> i & 1:
            g = GEN[i]
            for t in range(4):
                sa[t] += g[t]
            sk += g[4]
            sz += 1
            w += GEN_W[i]
    SUBS.append((mask, tuple(sa), sk, w, sz))
def rank_mod(mat, p):
    if not mat or not mat[0]:
        return 0
    m = [[x % p for x in row] for row in mat]
    nr = len(m)
    nc = len(m[0])
    r = 0
    for c in range(nc):
        piv = None
        for i in range(r, nr):
            if m[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        inv = pow(m[r][c], -1, p)
        for j in range(c, nc):
            m[r][j] = m[r][j] * inv % p
        for i in range(nr):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                for j in range(c, nc):
                    m[i][j] = (m[i][j] - f * m[r][j]) % p
        r += 1
        if r >= nr:
            break
    return r
def rank_Q(mat):
    if not mat or not mat[0]:
        return 0
    m = [[Fraction(x) for x in row] for row in mat]
    nr = len(m)
    nc = len(m[0])
    r = 0
    for c in range(nc):
        piv = None
        for i in range(r, nr):
            if m[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        pv = m[r][c]
        for j in range(c, nc):
            m[r][j] /= pv
        for i in range(nr):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                for j in range(c, nc):
                    m[i][j] -= f * m[r][j]
        r += 1
        if r >= nr:
            break
    return r
def betti_from_ranks(by_size, ranks, maxsz):
    out = []
    for i in range(0, maxsz + 2):
        d = i - 1
        if d == -1:
            n = 1
            rp = 0
            rc = ranks.get(0, 0)
        else:
            n = len(by_size.get(d + 1, []))
            rp = ranks.get(d, 0)
            rc = ranks.get(d + 1, 0)
        out.append(n - rp - rc)
    while out and out[-1] == 0:
        out.pop()
    return out
def process_b(a, k):
    w = sum(a) - k
    delta = []
    for mask, sa, sk, sw, sz in SUBS:
        if sw > w:
            continue
        ap = tuple(a[t] - sa[t] for t in range(4))
        if in_S(ap, k - sk):
            delta.append(mask)
    dset = set(delta)
    if len(delta) > 1:
        for v in range(10):
            bit = 1 << v
            if all((m | bit) in dset for m in delta):
                return None
    by_size = {}
    for m in delta:
        by_size.setdefault(bin(m).count('1'), []).append(m)
    maxsz = max(by_size.keys()) if by_size else 0
    mats = {}
    for d in range(1, maxsz + 1):
        cols = by_size.get(d + 1, [])
        rows = by_size.get(d, [])
        if not cols or not rows:
            mats[d] = []
            continue
        row_idx = {m: i for i, m in enumerate(rows)}
        mat = [[0] * len(cols) for _ in range(len(rows))]
        for j, cm in enumerate(cols):
            verts = [i for i in range(10) if cm >> i & 1]
            for jj, v in enumerate(verts):
                rm = cm ^ (1 << v)
                if rm in row_idx:
                    mat[row_idx[rm]][j] = (-1) ** jj
        mats[d] = mat
    n0 = len(by_size.get(1, []))
    r1 = {0: 1 if n0 > 0 else 0}
    r2 = {0: 1 if n0 > 0 else 0}
    for d, mat in mats.items():
        r1[d] = rank_mod(mat, 1000003)
        r2[d] = rank_mod(mat, 999983)
    if r1 != r2:
        re = {0: r1[0]}
        for d, mat in mats.items():
            re[d] = rank_Q(mat)
        bQ = betti_from_ranks(by_size, re, maxsz)
        bmods = {}
        for p in (2, 3, 5):
            rp = {0: re[0]}
            for d, mat in mats.items():
                rp[d] = rank_mod(mat, p)
            bmods[p] = betti_from_ranks(by_size, rp, maxsz)
        return (bQ, bmods)
    b_screen = betti_from_ranks(by_size, r1, maxsz)
    if all(v == 0 for v in b_screen):
        # Rational Betti numbers are zero because screened
        # field ranks cannot exceed rational ranks.
        # Still calculate the selected small-field homology.
        bQ = [0]
        bmods = {}
        for p in (2, 3, 5):
            rp = {0: r1[0]}
            for d, mat in mats.items():
                rp[d] = rank_mod(mat, p)
            bmods[p] = betti_from_ranks(
                by_size, rp, maxsz
            )
        return (bQ, bmods)
    re = {0: r1[0]}
    for d, mat in mats.items():
        re[d] = rank_Q(mat)
    bQ = betti_from_ranks(by_size, re, maxsz)
    bmods = {}
    for p in (2, 3, 5):
        rp = {0: re[0]}
        for d, mat in mats.items():
            rp[d] = rank_mod(mat, p)
        bmods[p] = betti_from_ranks(by_size, rp, maxsz)
    return (bQ, bmods)
W = int(sys.argv[1]) if len(sys.argv) > 1 else 12
t0 = time.time()
totals = [0] * 10
totalsF = {p: [0] * 10 for p in (2, 3, 5)}
nzQ = 0
nzF = {p: 0 for p in (2, 3, 5)}
total = 0
for s in range(0, 2 * W + 1):
    for a in itertools.product(range(s + 1), repeat=4):
        if sum(a) != s:
            continue
        for w in range(0, W + 1):
            k = s - w
            if not in_S(a, k):
                continue
            total += 1
            res = process_b(a, k)
            if res is None:
                continue
            bQ, bmods = res
            q_nonzero = any(v != 0 for v in bQ)
            f_nonzero = {
                p: any(v != 0 for v in bmods[p])
                for p in (2, 3, 5)
            }

            if not q_nonzero and not any(f_nonzero.values()):
                continue

            if q_nonzero:
                nzQ += 1

            for i, v in enumerate(bQ):
                totals[i] += v

            for p in (2, 3, 5):
                if f_nonzero[p]:
                    nzF[p] += 1
                for i, v in enumerate(bmods[p]):
                    totalsF[p][i] += v

            print(
                f"b={a},{k} w={w} Q={bQ} "
                f"F2={bmods[2]} F3={bmods[3]} "
                f"F5={bmods[5]}",
                flush=True
            )
print(
    f"WMAX {W} total_b {total} "
    f"nonzero_Q {nzQ} nonzero_F2 {nzF[2]} "
    f"nonzero_F3 {nzF[3]} nonzero_F5 {nzF[5]} "
    f"totals_Q {totals} totals_F2 {totalsF[2]} "
    f"totals_F3 {totalsF[3]} totals_F5 {totalsF[5]} "
    f"time {time.time() - t0:.1f}s",
    flush=True
)
