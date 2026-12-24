# AQ-TWOE: Two-Cross-Pair Arithmetic and Graph Structure

## Parameters

Let

    a = Ah, b = Bh, d = 2A-B, s = 2d
    t = 2A + (h/2-1)B, delta = t-s

Assume A < B < 2A, gcd(A,B)=1, h is even,
m_h = max{e : e divides A and gcd(e,h)=1},
B < 2A-m_h, and gcd(h,d)=1.

Then gcd(a,d)=1.

## Base graph

The undirected graph H has vertex set Z/aZ and indexed edges

    E_k = {(s+k) mod a, ((t+k) mod b) mod a}
    0 <= k < b.

Put p=h/2+1 and q=h/2-1. Direct modular arithmetic gives

    delta = a-pd
    t = a-qd
    p-q = 2.

Writing x=(s+k) mod a and y=((t+k) mod b) mod a,

    y-x = -pd (mod a),  k < delta
    y-x =  qd (mod a),  k >= delta.

Since d is invertible modulo a, z=d^(-1)x mod a
turns these displacements into -p and +q modulo a.

This is a restricted two-step circulant description, not the
unrestricted Cayley graph: source-step availability depends on k.

## Source-index regions

For z define k0=[d(z-2)]_a. Since a < b < 2a, the
source-index occurrences are k0 and possibly k0+a.

The three regions are:

    I:   0 <= k0 <= b-a-1       both steps
    II:  b-a <= k0 <= delta-1   -p step
    III: delta <= k0 < a        +q step

Their sizes are b-a, qd, and pd. Generated edges are undirected
and must be symmetrized when constructing adjacency.

## Finite observations

Computational sweeps reported that each tested component supports
exactly two residue classes modulo d, and that its coordinates form
contiguous intervals in two rows. These are finite observations,
not general theorems.

The quotient graph was path-shaped in the tested cases, but its
chronological edge order need not follow path traversal order.

## Correction record

The earlier claim that every individual edge joins adjacent residue
classes modulo d is false: same-residue edges occur. The weaker
two-residue component-support observation remains computational.

No general classification theorem, formal Lean proof, or peer-reviewed
novelty claim is asserted.
