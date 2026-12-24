from fractions import Fraction

T = (0, 0, 1, 2)
labels = (0, 1, 1, 0)
n = len(T)

def rank(columns):
    a = [
        [Fraction(columns[j][i]) for j in range(len(columns))]
        for i in range(n)
    ]
    if not a:
        return 0

    r = 0
    for c in range(len(columns)):
        p = next((i for i in range(r, n) if a[i][c]), None)
        if p is None:
            continue
        a[r], a[p] = a[p], a[r]
        z = a[r][c]
        a[r] = [v / z for v in a[r]]

        for i in range(n):
            if i != r:
                z = a[i][c]
                a[i] = [a[i][j] - z * a[r][j]
                        for j in range(len(columns))]
        r += 1
        if r == n:
            break
    return r

def K(v):
    return tuple(v[T[x]] for x in range(n))

b0 = tuple(int(x == 0) for x in labels)
b1 = tuple(int(x == 1) for x in labels)

layers = [[b0, b1]]
for _ in range(3):
    layers.append([K(v) for v in layers[-1]])

early = layers[0] + layers[1]
full = [v for layer in layers for v in layer]

# Direct signatures through time 1.
signatures = [
    (labels[x], labels[T[x]])
    for x in range(n)
]
assert len(set(signatures)) == n

d_star = rank(early)
d_full = rank(full)

assert d_star == 3
assert d_full == 4
assert K(K(b0)) == (1, 1, 1, 0)

print("AQ_FDDS005_INDEPENDENT_WITNESS_PASS")
print("T:", T)
print("labels:", labels)
print("itinerary signatures:", signatures)
print("d_star:", d_star)
print("d_full:", d_full)
print("late_growth:", d_full - d_star)
for k, layer in enumerate(layers):
    print("k=", k, layer)
