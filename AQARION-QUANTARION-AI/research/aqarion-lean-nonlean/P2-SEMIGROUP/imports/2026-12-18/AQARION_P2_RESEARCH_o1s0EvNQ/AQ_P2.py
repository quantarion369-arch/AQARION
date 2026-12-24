from itertools import combinations
from math import comb
from collections import defaultdict
import time, json, hashlib

FIELDS = (2, 3, 32003)

def rank_mod(A, p):
    if not A:
        return 0
    A = [[x % p for x in row] for row in A]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        pivot = next((i for i in range(r,m) if A[i][c]), None)
        if pivot is None:
            continue
        A[r], A[pivot] = A[pivot], A[r]
        inv = pow(A[r][c], -1, p)
        A[r] = [(x*inv) % p for x in A[r]]
        for i in range(m):
            if i != r and A[i][c]:
                q = A[i][c]
                A[i] = [(A[i][j]-q*A[r][j]) % p
                        for j in range(n)]
        r += 1
        if r == m:
            break
    return r

def build(n):
    N = 2*n
    nonfaces = []
    for i in range(n):
        nonfaces.append(sum(1 << j for j in range(n) if j != i))
        nonfaces.append((1 << i) | (1 << (n+i)))
    for i in range(n):
        for j in range(i+1,n):
            nonfaces.append((1 << (n+i)) | (1 << (n+j)))
    return N, nonfaces

def is_face(mask, nonfaces):
    return not any(mask & f == f for f in nonfaces)

def homology(n, p):
    N, nonfaces = build(n)
    faces = [[] for _ in range(N+1)]
    for size in range(N+1):
        for c in combinations(range(N), size):
            mask = sum(1 << x for x in c)
            if is_face(mask, nonfaces):
                faces[size].append(mask)

    ranks = [0]*(N+2)
    for k in range(1,N+1):
        cols = faces[k]
        rows = faces[k-1]
        if not cols or not rows:
            continue
        pos = {x:i for i,x in enumerate(rows)}
        A = [[0]*len(cols) for _ in rows]
        for j,mask in enumerate(cols):
            bits = [i for i in range(N) if mask >> i & 1]
            for t,v in enumerate(bits):
                sub = mask ^ (1 << v)
                A[pos[sub]][j] = 1 if t % 2 == 0 else -1
        ranks[k] = rank_mod(A,p)

    # Reduced homology, including the augmented degree -1.
    beta = {}
    for k in range(N+1):
        dim = len(faces[k])
        beta[k-1] = dim-ranks[k]-ranks[k+1]
    return beta

def proposed(n):
    d=n-2
    out=defaultdict(int)
    out[(0,0)] += 1
    out[(n+1,n*(n-1))] += 1
    for i in range(1,n+1):
        terms = [
            ( (i-1)*d+2, (n-i+1)*comb(n,i-2) if i>=2 else 0 ),
            ( i*d+1, 2*(n-i+1)*comb(n,i-1) ),
            ( (i+1)*d, i*comb(n,i+1) if i+1<=n else 0 )
        ]
        for degree,rank in terms:
            if rank:
                out[(i,degree)] += rank
    return dict(sorted(out.items()))

def run(n):
    start=time.time()
    tables=[]
    for p in FIELDS:
        total=defaultdict(int)
        for mask_size in range(2*n+1):
            for c in combinations(range(2*n),mask_size):
                mask=sum(1<<x for x in c)
                N,nf=build(n)
                if not is_face(mask,nf):
                    continue
                # Compute induced subcomplex directly.
                verts=list(c)
                local_nf=[]
                for f in nf:
                    if (f & mask) == f:
                        loc=sum(1<<j for j,v in enumerate(verts)
                                if f>>v&1)
                        local_nf.append(loc)
                faces=[[] for _ in range(len(verts)+1)]
                for s in range(len(verts)+1):
                    for q in combinations(range(len(verts)),s):
                        m=sum(1<<j for j in q)
                        if is_face(m,local_nf):
                            faces[s].append(m)
                ranks=[0]*(len(verts)+2)
                for k in range(1,len(verts)+1):
                    rows=faces[k-1]; cols=faces[k]
                    pos={v:i for i,v in enumerate(rows)}
                    A=[[0]*len(cols) for _ in rows]
                    for j,m in enumerate(cols):
                        bits=[b for b in range(len(verts)) if m>>b&1]
                        for t,b in enumerate(bits):
                            A[pos[m^(1<<b)]][j]=1 if t%2==0 else -1
                    ranks[k]=rank_mod(A,p)
                for k in range(len(verts)+1):
                    h=len(faces[k])-ranks[k]-ranks[k+1]
                    if h:
                        total[(k-1,mask_size)] += h
        tables.append(dict(total))
    agreement = tables[0] == tables[1] == tables[2]
    weighted=defaultdict(int)
    for (q,s),v in tables[0].items():
        # Each support contributes with its number of E/B vertices;
        # this aggregate is support-size indexed, not weighted degree.
        weighted[(q,s)] += v
    print("n =",n,
          "| supports =",4**n,
          "| fields agree =",agreement,
          "| time =",round(time.time()-start,2),"s")
    print("  nonzero support-homology entries:",len(tables[0]))
    print("  weighted Betti formula: NOT ASSERTED BY THIS SUPPORT-SIZE AGGREGATE")
    return agreement

print("AQARION PROJECT 2 — TERMUX AUDIT")
print("Fields:",FIELDS)
print("No external Python packages required.")
for n in range(3,10):
    try:
        ok=run(n)
        if not ok:
            print("FIELD DISAGREEMENT at n =",n)
            break
    except Exception as e:
        print("STOP n =",n,"ERROR:",repr(e))
        break
