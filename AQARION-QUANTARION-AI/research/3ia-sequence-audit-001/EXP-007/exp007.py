#!/usr/bin/env python3
"""AQARION EXP-007: mining-adjusted property-surprise comparison."""
import itertools, math, platform, sys
from hashlib import sha256

ALPHABET = (5, 8, 13)
OBS = (8, 13, 8, 5, 13, 8)
FIB = {1, 2, 3, 5, 8, 13, 21, 34, 55, 89}
IDX = {5: 5, 8: 6, 13: 7}
TOP_K = 8

def is_prime(n):
    return n > 1 and all(n % d for d in range(2, math.isqrt(n) + 1))
def is_square(n): return math.isqrt(n) ** 2 == n
def is_tri(n): return any(k * (k + 1) // 2 == n for k in range(1, 30))
def tv(s): return sum(abs(a - b) for a, b in zip(s, s[1:]))
def lag3(s): return sum((s[i] - s[i + 3]) ** 2 for i in range(3))

pool = {}
for m in range(2, 14):
    for r in range(m):
        pool[f"sum%{m}=={r}"] = lambda s, m=m, r=r: sum(s) % m == r
        pool[f"tv%{m}=={r}"] = lambda s, m=m, r=r: tv(s) % m == r
        pool[f"prod%{m}=={r}"] = lambda s, m=m, r=r: math.prod(s) % m == r
for name, fn in (("fib", lambda n: n in FIB), ("prime", is_prime),
                 ("square", is_square), ("tri", is_tri)):
    pool["sum_" + name] = lambda s, fn=fn: fn(sum(s))
pool["tv_fib"] = lambda s: tv(s) in FIB
pool["tv_prime"] = lambda s: is_prime(tv(s))
pool["first_eq_last"] = lambda s: s[0] == s[-1]
pool["palindrome"] = lambda s: s == s[::-1]
pool["no_adj_equal"] = lambda s: all(a != b for a, b in zip(s, s[1:]))
pool["period3"] = lambda s: all(s[i] == s[i + 3] for i in range(3))
pool["period2"] = lambda s: all(s[i] == s[i + 2] for i in range(4))
pool["lag3sq<=9"] = lambda s: lag3(s) <= 9
pool["uses_all3"] = lambda s: len(set(s)) == 3
pool["prime_entries_sum_prime"] = lambda s: is_prime(sum(v for v in s if is_prime(v)))
pool["index_sum_prime"] = lambda s: is_prime(sum(IDX[v] for v in s))
pool["tv_eq_2max"] = lambda s: tv(s) == 2 * max(s)
pool["first_half_sum_fib"] = lambda s: sum(s[:3]) in FIB
pool["second_half_sum_fib"] = lambda s: sum(s[3:]) in FIB
pool["halfsum_diff_fib"] = lambda s: abs(sum(s[:3]) - sum(s[3:])) in FIB

names = list(pool)
seqs = list(itertools.product(ALPHABET, repeat=6))
M = [[pool[n](s) for n in names] for s in seqs]
rate = [sum(row[j] for row in M) / len(seqs) for j in range(len(names))]

def surprise(i, k=TOP_K):
    ps = sorted(rate[j] for j in range(len(names)) if M[i][j])
    return sum(-math.log10(p) for p in ps[:k])

io = seqs.index(OBS)
print("AQARION_EXP007")
print("python:", sys.version.split()[0])
print("platform:", platform.platform())
print("pool_size:", len(names))
print("sequences:", len(seqs))
for k in (3, 5, 8, 12, 20):
    sc = [surprise(i, k) for i in range(len(seqs))]
    ge = sum(x >= sc[io] - 1e-9 for x in sc)
    print(f"top_k={k} observed_score={sc[io]:.2f} count_ge_observed={ge}/729 fraction={ge/729:.3f}")
    if k == TOP_K:
        assert len(names) == 289
        assert f"{sc[io]:.2f}" == "8.72"
        assert ge == 289
print("RESULT: ALL ASSERTIONS PASSED")
print("script_sha256:", sha256(open(__file__, "rb").read()).hexdigest())
