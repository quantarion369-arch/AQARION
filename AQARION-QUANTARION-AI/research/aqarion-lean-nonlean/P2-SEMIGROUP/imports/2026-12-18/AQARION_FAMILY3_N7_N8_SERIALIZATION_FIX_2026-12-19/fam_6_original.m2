n=6;
R = ZZ/32003[a, e_1..e_n, b_1..b_n, c, Degrees => {1} | toList(n:1) | toList(n:n-2) | {n-2}];
f = apply(toList(1..n), i -> a*b_i - product(select(toList(1..n), j -> j != i), j -> e_j));
g = apply(toList(1..n), i -> e_i*b_i - a*c);
h = flatten apply(toList(1..n), i -> apply(select(toList(1..n), j -> j > i), j -> b_i*b_j - c*product(select(toList(1..n), k -> k != i and k != j), k -> e_k)));
I = ideal(f|g|h);
print("n = " | toString n | "  dim R/I = " | toString dim(R/I) | "  expected " | toString(n+1));
print betti res I;
