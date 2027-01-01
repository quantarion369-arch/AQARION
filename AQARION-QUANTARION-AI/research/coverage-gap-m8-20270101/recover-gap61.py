import sys, os, hashlib, pickle

src = open("xcheck_fast.py").read()

old = '''t0=time.time(); ng=sum(1 for c in chains if fg(c)); nr=sum(1 for c in chains if fr(c))
print("fast: gated",ng,"relaxed",nr,"seconds",round(time.time()-t0),flush=True)'''

new = '''t0=time.time()
gated = [c for c in chains if fg(c)]
relaxed = [c for c in chains if fr(c)]
gap = [c for c in relaxed if not fg(c)]
ng, nr = len(gated), len(relaxed)

print("fast: gated", ng, "relaxed", nr,
      "gap", len(gap), "seconds", round(time.time()-t0), flush=True)

assert len(chains) == 2061, ("admissible mismatch", len(chains))
assert nr == 712, ("relaxed mismatch", nr)
assert ng == 651, ("gated mismatch", ng)
assert len(gap) == 61, ("gap mismatch", len(gap))

tmp = "gap61.pkl.tmp"
with open(tmp, "wb") as f:
    pickle.dump(gap, f, protocol=pickle.HIGHEST_PROTOCOL)
    f.flush()
    os.fsync(f.fileno())
os.replace(tmp, "gap61.pkl")

with open("gap61.pkl", "rb") as f:
    check = pickle.load(f)

assert check == gap and len(check) == 61
print("PICKLE VERIFIED:", len(check), "witnesses")
print("SHA256:", hashlib.sha256(open("gap61.pkl","rb").read()).hexdigest())
print("LENGTH DISTRIBUTION:")
from collections import Counter
print(dict(sorted(Counter(map(len,check)).items())))
'''

if old not in src:
    raise SystemExit("PATCH FAILED: expected xcheck_fast.py census block not found")

src = src.replace(old, new)
sys.argv = ["xcheck_fast.py", "8", "fast"]
exec(compile(src, "xcheck_fast.py", "exec"), {"__name__": "__main__", "pickle": pickle, "os": os, "hashlib": hashlib})
