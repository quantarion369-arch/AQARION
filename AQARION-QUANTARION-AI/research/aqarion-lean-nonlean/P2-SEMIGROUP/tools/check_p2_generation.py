from fractions import Fraction as F
from itertools import product, combinations

GENERATORS = [
    (0, 0, 0, 0, -1),
    (1, 0, 0, 0, 0),
    (0, 1, 0, 0, 0),
    (0, 0, 1, 0, 0),
    (0, 0, 0, 1, 0),
    (0, 1, 1, 1, 1),
    (1, 0, 1, 1, 1),
    (1, 1, 0, 1, 1),
    (1, 1, 1, 0, 1),
    (1, 1, 1, 1, 2),
]
CONE_FORMS = [
    (1, 0, 0, 0, 0),
    (0, 1, 0, 0, 0),
    (0, 0, 1, 0, 0),
    (0, 0, 0, 1, 0),
    (1, 1, 0, 0, -1),
    (1, 0, 1, 0, -1),
    (1, 0, 0, 1, -1),
    (0, 1, 1, 0, -1),
    (0, 1, 0, 1, -1),
    (0, 0, 1, 1, -1),
]
INTERIOR_GENERATOR = (1, 1, 1, 1, 1)
BOX_A = 5
BOX_K_MIN = -5
BOX_K_MAX = 10

def in_S(a, k):
    if any(x < 0 for x in a):
        return False
    for i in range(4):
        for j in range(i + 1, 4):
            if a[i] + a[j] < k:
                return False
    return True

def gen_decomp_ok(a, k):
    A = (0, 0, 0, 0, -1)
    E = [(1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0), (0, 0, 0, 1, 0)]
    B = [(0, 1, 1, 1, 1), (1, 0, 1, 1, 1), (1, 1, 0, 1, 1), (1, 1, 1, 0, 1)]
    C = (1, 1, 1, 1, 2)
    coeffs = []
    if k <= 0:
        coeffs = [(A, -k)] + [(E[i], a[i]) for i in range(4)]
    else:
        deficient = [i for i in range(4) if 2 * a[i] < k]
        if deficient:
            i = deficient[0]
            coeffs = [(C, a[i]), (B[i], k - 2 * a[i])]
            for j in range(4):
                if j != i:
                    coeffs.append((E[j], a[j] + a[i] - k))
        else:
            c = (k + 1) // 2
            q = 2 * c - k
            coeffs = [(A, q), (C, c)] + [(E[i], a[i] - c) for i in range(4)]
    if any(cf < 0 for _, cf in coeffs):
        return False
    s = [0] * 5
    for g, cf in coeffs:
        for t in range(5):
            s[t] += cf * g[t]
    return tuple(s) == tuple(a) + (k,)

def solve_exact(Amat, bvec):
    n = len(Amat)
    m = len(Amat[0])
    M = [[F(Amat[i][j]) for j in range(m)] + [F(bvec[i])] for i in range(n)]
    where = [-1] * m
    row = 0
    for col in range(m):
        sel = -1
        for i in range(row, n):
            if M[i][col] != 0:
                sel = i
                break
        if sel == -1:
            continue
        M[row], M[sel] = M[sel], M[row]
        where[col] = row
        piv = M[row][col]
        M[row] = [x / piv for x in M[row]]
        for i in range(n):
            if i != row and M[i][col] != 0:
                factor = M[i][col]
                M[i] = [M[i][j] - factor * M[row][j] for j in range(m + 1)]
        row += 1
    ans = [F(0)] * m
    for j in range(m):
        if where[j] != -1:
            ans[j] = M[where[j]][m]
    for i in range(n):
        s = sum(F(Amat[i][j]) * ans[j] for j in range(m))
        if s != F(bvec[i]):
            return None
    return ans

def cone_contains_rational(pt):
    dim = len(pt)
    ptF = [F(x) for x in pt]
    for subset in combinations(range(len(GENERATORS)), dim):
        Amat = [[F(GENERATORS[c][r]) for c in subset] for r in range(dim)]
        sol = solve_exact(Amat, ptF)
        if sol is not None and all(s >= 0 for s in sol):
            return True, subset, sol
    return False, None, None

if __name__ == "__main__":
    total = 0
    fails = []
    for a in product(range(BOX_A + 1), repeat=4):
        for k in range(BOX_K_MIN, BOX_K_MAX + 1):
            if in_S(list(a), k):
                total += 1
                if not gen_decomp_ok(list(a), k):
                    fails.append((a, k))
    print("generation box total:", total)
    print("generation fails:", len(fails))
    print("first fails:", fails[:5])
    itotal = 0
    ifails = []
    for a in product(range(1, BOX_A + 1), repeat=4):
        for k in range(BOX_K_MIN, BOX_K_MAX + 1):
            if all(a[i] + a[j] >= k + 1 for i in range(4) for j in range(i + 1, 4)):
                itotal += 1
                diff_a = tuple(a[i] - INTERIOR_GENERATOR[i] for i in range(4))
                diff_k = k - INTERIOR_GENERATOR[4]
                if not in_S(list(diff_a), diff_k):
                    ifails.append(((a, k), (diff_a, diff_k)))
    print("interior box total:", itotal)
    print("interior fails:", len(ifails))
    print("first interior fails:", ifails[:5])
    ok, subset, coeffs = cone_contains_rational([F(1), F(1), F(1), F(1), F(1)])
    print("rational cone check for interior generator:", ok, coeffs)
