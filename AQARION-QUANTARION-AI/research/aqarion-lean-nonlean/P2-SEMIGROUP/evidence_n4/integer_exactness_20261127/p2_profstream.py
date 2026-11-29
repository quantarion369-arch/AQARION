import sys
WMAX=int(sys.argv[1]) if len(sys.argv)>1 else 50
seen=set()
for w in range(WMAX+1):
    new=0
    for a0 in range(w+1):
        for a1 in range(w+1-a0):
            for a2 in range(w+1-max(a0,a1)):
                if a0+a2>w or a1+a2>w: continue
                for a3 in range(w+1):
                    if a0+a3>w or a1+a3>w or a2+a3>w: continue
                    P=(min(a3,5),min(a2,5),min(w-a0-a1,5),min(a1,5),min(w-a0-a2,5),
                       min(w-a0-a3,5),min(a0,5),min(w-a1-a2,5),min(w-a1-a3,5),min(w-a2-a3,5))
                    if P not in seen:
                        seen.add(P); new+=1
    print(w,new,len(seen),flush=True)
