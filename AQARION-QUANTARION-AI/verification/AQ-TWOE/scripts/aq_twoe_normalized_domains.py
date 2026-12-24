from math import gcd
import aq_twoe_component_structure as m

def invmod(x,n):
    return pow(x,-1,n)

def cyclic_interval(start,length,n):
    return {(start+i) % n for i in range(length)}

print("AQ TWOE NORMALIZED TWO-STEP GRAPH")
print("")

for A,B,h,d in m.admissible():
    if (A,B,h) not in (
        (4,5,4), (6,7,4), (16,23,4),
        (8,11,4), (8,13,4), (4,5,8)
    ):
        continue

    a,b,s,t,edges,adj = m.build(A,B,h,d)
    p = h//2+1
    q = h//2-1
    delta = a-p*d
    assert t == a-q*d
    u = invmod(d,a)

    plus_x = cyclic_interval(s,delta,a)
    minus_x = cyclic_interval(s+delta,b-delta,a)

    plus_z = {(u*x)%a for x in plus_x}
    minus_z = {(u*x)%a for x in minus_x}

    bad = 0
    for x,y,k in edges:
        zx,zy = (u*x)%a, (u*y)%a
        if k < delta:
            good = (zy-zx)%a == (-p)%a
        else:
            good = (zy-zx)%a == q%a
        if not good:
            bad += 1

    print("PARAMETERS", (A,B,h,d))
    print("a,b =",a,b, "p,q =",p,q)
    print("delta,t =",delta,t)
    print("inverse(d) mod a =",u)
    print("gcd(a,p,q) =",gcd(a,gcd(p,q)))
    print("source domain sizes =",len(plus_x),len(minus_x))
    print("domain intersection =",len(plus_x & minus_x))
    print("normalized plus domain =",sorted(plus_z))
    print("normalized minus domain =",sorted(minus_z))
    print("edge displacement failures =",bad)
    print("")

