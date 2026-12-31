#!/bin/bash
set -eu
cd "$HOME/aqarion-independent-check-ysyh_t1d" || exit 1

cat > gen_syzgen3.py << 'PY'
import sys
def gen(n, field, out):
    gens = []
    gens += [('f', i) for i in range(1, n+1)]
    gens += [('g', i) for i in range(1, n+1)]
    h_pairs = [(i, j) for i in range(1, n+1) for j in range(i+1, n+1)]
    gens += [('h', i, j) for i, j in h_pairs]
    idx = {g: k for k, g in enumerate(gens)}
    ngen = len(gens)
    def E(i): return f"e_{i}"
    def B(i): return f"b_{i}"
    def P(excl):
        vs = [E(k) for k in range(1, n+1) if k not in excl]
        return "*".join(vs) if vs else "1"
    cols = []
    def add_col(entries):
        col = {}
        for row, mon in entries:
            col[row] = mon
        cols.append(col)
    for i in range(1, n):
        add_col([(idx[('f', i)], E(i)), (idx[('f', n)], f"-{E(n)}"), (idx[('g', i)], "-a"), (idx[('g', n)], "a")])
    for i in range(1, n+1):
        for j in range(1, n+1):
            if i == j: continue
            hi, hj = sorted((i, j))
            add_col([(idx[('h', hi, hj)], "a"), (idx[('f', j)], f"-{B(i)}"), (idx[('g', i)], f"-{P({i, j})}")])
    for i in range(1, n+1):
        for j in range(1, n+1):
            if i == j: continue
            hi, hj = sorted((i, j))
            add_col([(idx[('g', j)], B(i)), (idx[('h', hi, hj)], f"-{E(j)}"), (idx[('f', i)], "c")])
    for i in range(1, n+1):
        for j in range(i+1, n+1):
            for k in range(j+1, n+1):
                p = P({i, j, k})
                cp = f"c*{p}"
                add_col([(idx[('h', i, j)], B(k)), (idx[('h', j, k)], f"-{B(i)}"), (idx[('g', k)], cp), (idx[('g', i)], f"-{cp}")])
                add_col([(idx[('h', i, k)], B(j)), (idx[('h', j, k)], f"-{B(i)}"), (idx[('g', j)], cp), (idx[('g', i)], f"-{cp}")])
    ncols = len(cols)
    expected = (n-1) + 2*n*(n-1) + 2*(n*(n-1)*(n-2)//6)
    assert ncols == expected, f"{ncols} != {expected}"
    rows = []
    for r in range(ngen):
        entries = [cols[c].get(r, "0") for c in range(ncols)]
        rows.append("    {" + ", ".join(entries) + "}")
    lines = [
        f"n = {n};",
        f"R = {field}[a, e_1..e_{n}, b_1..b_{n}, c, Degrees => {{1}} | toList(n:1) | toList(n:n-2) | {{n-2}}];",
        "f = apply(toList(1..n), i -> a*b_i - product(select(toList(1..n), j -> j != i), j -> e_j));",
        "g = apply(toList(1..n), i -> e_i*b_i - a*c);",
        "h = flatten apply(toList(1..n), i -> apply(select(toList(1..n), j -> j > i), j -> b_i*b_j - c*product(select(toList(1..n), k -> k != i and k != j), k -> e_k)));",
        "D1 = matrix {f|g|h};",
        "S = matrix {",
        ",\n".join(rows),
        "};",
        "K = ker D1;",
        "assert(D1*S == 0);",
        'print("D1*S == 0: PASS");',
        "assert(isSubset(image S, K));",
        'print("image S subset ker D1: PASS");',
        "assert(isSubset(K, image S));",
        'print("ker D1 subset image S: PASS");',
        'print("AQARION_SYZGEN_PASS");',
    ]
    open(out, "w").write("\n".join(lines) + "\n")
    print(f"WROTE {out} columns={ncols}")
if __name__ == "__main__":
    gen(int(sys.argv[1]), sys.argv[2], sys.argv[3])
PY

python3 gen_syzgen3.py 5 QQ syzgen_n5_QQ.m2
python3 gen_syzgen3.py 5 ZZ/2 syzgen_n5_F2.m2
sha256sum gen_syzgen3.py syzgen_n5_QQ.m2 syzgen_n5_F2.m2

proot-distro login aqarion-m2 --bind "$HOME/aqarion-independent-check-ysyh_t1d:/work" -- /bin/bash -lc '
set -eu -o pipefail
cd /work
M2 --script syzgen_n5_QQ.m2 2>&1 | tee syzgen_n5_QQ.log; echo "M2_N5_QQ_RC=${PIPESTATUS[0]}"
M2 --script syzgen_n5_F2.m2 2>&1 | tee syzgen_n5_F2.log; echo "M2_N5_F2_RC=${PIPESTATUS[0]}"
'
echo "=== DONE ==="
grep -h "PASS\|RC=" syzgen_n5_QQ.log syzgen_n5_F2.log || true
