import sys
m=int(sys.argv[1]); sys.argv=["x",str(m)]
s=open("two_level_check.py").read().split("good=sum")[0]
line="            elif size[ch_of[d][0]]>1 and not trig: ok=False;break\n"
assert line in s
s2=s.replace(line,"")
L={}; exec(s2,L)
Lr={k for k,ch in L["adm"].items() if L["solvable"](ch)}
src=open("reduction_census.py").read().split("M=int(sys.argv[1])")[0]
gate="if all(len(b)==1 or set(b)&im for b in blocks.values()): raw.add(chain(g,p))"
R={}; exec(src.replace(gate,"raw.add(chain(g,p))"),R)
reps={1:[(0,)]}
for k in range(2,m+1): reps[k]=R["gen_reps"](k,reps[k-1])
U=R["census"](m,reps[m])
print("m",m,"relaxed L'",len(Lr),"U",len(U),"equal",Lr==U,"only L'",len(Lr-U),"only U",len(U-Lr))
