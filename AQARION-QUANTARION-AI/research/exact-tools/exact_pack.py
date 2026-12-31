from fractions import Fraction as F

def exact(x):
    if isinstance(x, bool) or not isinstance(x, (int, str, F)):
        raise TypeError("Use integer, Fraction, or text like '1/3'. Got " + repr(x))
    return F(x)

def matrix(M):
    if not M or not M[0] or any(len(r) != len(M[0]) for r in M):
        raise ValueError("Matrix must be non-empty and rectangular")
    return [[exact(x) for x in r] for r in M]

def row_sum_check(M, q):
    q = exact(q)
    sums = [sum(r, F(0)) for r in matrix(M)]
    bad = [i for i, s in enumerate(sums) if s != q]
    return {"pass": not bad, "sums": [str(s) for s in sums], "failed_rows": bad}

def is_transition_matrix(M):
    try:
        Mm = matrix(M)
    except Exception:
        return False
    if any(x < 0 for r in Mm for x in r):
        return False
    return all(sum(r, F(0)) == 1 for r in Mm)

def multiply(A, B):
    A, B = matrix(A), matrix(B)
    if len(A[0]) != len(B):
        raise ValueError("Columns of A must equal rows of B")
    return [[sum((a * b for a, b in zip(row, col)), F(0)) for col in zip(*B)] for row in A]

def power(P, n):
    P = matrix(P)
    if len(P) != len(P[0]):
        raise ValueError("Matrix must be square")
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("n must be a whole number, 0 or more")
    R = [[F(int(i == j)) for j in range(len(P))] for i in range(len(P))]
    base = [row[:] for row in P]
    while n > 0:
        if n % 2 == 1:
            R = multiply(R, base)
        base = multiply(base, base)
        n //= 2
    return R

def lump_check_standard(P, partition):
    Pm = matrix(P)
    n = len(Pm)
    flat = [i for block in partition for i in block]
    if sorted(flat) != list(range(n)):
        return False, ("partition must cover each state exactly once",)
    if any(len(block) == 0 for block in partition):
        return False, ("empty block",)
    for A in partition:
        for B in partition:
            vals = set()
            for i in A:
                s = sum((Pm[i][j] for j in B), F(0))
                vals.add(s)
            if len(vals) != 1:
                return False, (A, B, sorted([str(v) for v in vals]))
    return True, None

def show(M):
    for row in M:
        print("[" + ", ".join(str(x) for x in row) + "]")

if __name__ == "__main__":
    P = [["1/2", "1/3", "1/6"], ["1/4", "1/2", "1/4"], ["1/3", "1/3", "1/3"]]
    print(row_sum_check(P, 1))
    print("is_transition:", is_transition_matrix(P))
    show(power(P, 2))
    T1 = [["0", "1", "0"], ["1/2", "0", "1/2"], ["0", "1", "0"]]
    print("Trap1 P2[0,1]:", power(T1, 2)[0][1])
    U = [["1/3"] * 3 for _ in range(3)]
    print("Trap2 P2==P:", power(U, 2) == matrix(U))
    T3 = [["1", "0", "0"], ["1/3", "1/3", "1/3"], ["1/3", "1/3", "1/3"]]
    print("Trap3 P10 row1:", [str(x) for x in power(T3, 10)[1]])
    M6 = [["1/2", "1/2", "0"], ["0", "3/2", "-1/2"], ["1/3", "1/3", "1/3"]]
    print("Page6 is_transition:", is_transition_matrix(M6))
    print("Page6 M2==M:", power(M6, 2) == matrix(M6))
    print("lump standard:", lump_check_standard([[1, 0, 1], [0, 1, 1], [1, 0, 1]], [[0, 1], [2]]))
    try:
        exact("1/0")
    except ZeroDivisionError:
        print("exact 1/0 raises ZeroDivisionError")
