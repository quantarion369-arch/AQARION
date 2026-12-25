import json, re, hashlib
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent
src = ROOT / "input_projection.json"
data = json.loads(src.read_text())

def parse_case(s):
    m = re.fullmatch(r"h(\d+)_A(\d+)_B(\d+)", s)
    if not m:
        raise ValueError("Bad case: " + str(s))
    return tuple(map(int, m.groups()))

def signs(ds):
    return {
        "+" if x > 0 else "-" if x < 0 else "0"
        for x in ds
    }

hstats = defaultdict(Counter)
global_stats = Counter()
edge_counts = Counter()
records_by_h = Counter()
exceptions = []

for r in data:
    h, A, B = parse_case(r["case"])
    records_by_h[h] += 1
    d = 2*A - B
    q = h//2 - 1

    for family in ("early", "late"):
        es = sorted(
            (e for e in r["cross_edge_records"]
             if e["family"] == family),
            key=lambda e: e["k"]
        )
        edge_counts[family] += len(es)

        ks = [e["k"] for e in es]
        xs = [e["x"] for e in es]
        ys = [e["y"] for e in es]

        dk = [ks[i+1]-ks[i] for i in range(len(ks)-1)]
        dx = [xs[i+1]-xs[i] for i in range(len(xs)-1)]
        dy = [ys[i+1]-ys[i] for i in range(len(ys)-1)]

        checks = {
            "count": len(es) == q,
            "k_step": all(v == d for v in dk),
            "paired_x_abs_step": all(abs(v) == d for v in dx),
            "paired_y_abs_step": all(abs(v) == d for v in dy),
            "x_direction_constant": len(signs(dx)) <= 1,
            "y_direction_constant": len(signs(dy)) <= 1,
        }

        for name, passed in checks.items():
            hstats[h][name] += int(passed)
            global_stats[family + "_" + name] += int(passed)

        if not all(checks.values()):
            exceptions.append({
                "case": r["case"],
                "component": r["component"],
                "family": family,
                "checks": checks
            })

result = {
    "records": len(data),
    "records_by_h": dict(sorted(records_by_h.items())),
    "indexed_edges_by_family": dict(sorted(edge_counts.items())),
    "global_results": dict(sorted(global_stats.items())),
    "h_results": {
        str(h): dict(sorted(counts.items()))
        for h, counts in sorted(hstats.items())
    },
    "exceptions": exceptions,
    "exception_count": len(exceptions),
    "projection_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
}

assert result["records"] == 2936
assert result["records_by_h"] == {4:734, 8:734, 16:734, 32:734}
assert result["indexed_edges_by_family"] == {
    "early":19084, "late":19084
}
assert result["exception_count"] == 0

out = ROOT / "verification.json"
out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps({
    "status": "PASS",
    "records": result["records"],
    "records_by_h": result["records_by_h"],
    "indexed_edges_by_family": result["indexed_edges_by_family"],
    "exceptions": result["exception_count"],
    "verification_sha256":
        hashlib.sha256(out.read_bytes()).hexdigest()
}, indent=2))
