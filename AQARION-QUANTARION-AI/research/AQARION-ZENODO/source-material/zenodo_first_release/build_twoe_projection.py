import json, hashlib
from pathlib import Path
from collections import Counter, defaultdict

base = Path.home() / "qh/proof_audit"
out = Path.home() / "qh/zenodo_first_release/twoe_candidate"
out.mkdir(parents=True, exist_ok=True)

source = base / "aq_two_row_branch_full_records.json"
old_report = base / "aq_two_row_paired_progression.json"

def digest(data):
    return hashlib.sha256(data).hexdigest()

raw = source.read_bytes()
records = json.loads(raw)
expected = json.loads(old_report.read_text())

projection = []
hcounts = Counter()
edge_counts = Counter()

for r in records:
    h = int(r["case"].split("_")[0][1:])
    hcounts[h] += 1

    edges = [
        {
            "family": e["family"],
            "k": e["k"],
            "x": e["x"],
            "y": e["y"],
        }
        for e in r["cross_edge_records"]
    ]

    for e in edges:
        edge_counts[e["family"]] += 1

    projection.append({
        "case": r["case"],
        "component": r["component"],
        "cross_edge_records": edges,
    })

compact = (
    json.dumps(projection, sort_keys=True,
               separators=(",", ":")) + "\n"
).encode()

target = out / "input_projection.json"
target.write_bytes(compact)

# Exact field-by-field projection check.
assert len(projection) == len(records)

for original, reduced in zip(records, projection):
    assert original["case"] == reduced["case"]
    assert original["component"] == reduced["component"]

    expected_edges = [
        {k: e[k] for k in ("family", "k", "x", "y")}
        for e in original["cross_edge_records"]
    ]
    assert expected_edges == reduced["cross_edge_records"]

# Re-run the paired-progression checks.
stats = defaultdict(Counter)
global_stats = Counter()
exceptions = 0

def signs(ds):
    return set(
        "+" if x > 0 else "-" if x < 0 else "0"
        for x in ds
    )

for r in projection:
    h = int(r["case"].split("_")[0][1:])
    A = int(r["case"].split("_")[1][1:])
    B = int(r["case"].split("_")[2][1:])
    d = 2*A-B
    q = h//2-1

    for family in ("early", "late"):
        es = sorted(
            (e for e in r["cross_edge_records"]
             if e["family"] == family),
            key=lambda e: e["k"]
        )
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
            stats[h][name] += passed
            global_stats[f"{family}_{name}"] += passed

        if not all(checks.values()):
            exceptions += 1

assert len(projection) == expected["record_count"]
assert exceptions == expected["exception_count"]
assert dict(global_stats) == expected["global_results"]

actual_h = {
    str(h): dict(c) for h, c in sorted(stats.items())
}
assert actual_h == expected["h_results"]

manifest = {
    "source_file": source.name,
    "source_bytes": len(raw),
    "source_sha256": digest(raw),
    "projection_file": target.name,
    "projection_bytes": len(compact),
    "projection_sha256": digest(compact),
    "records": len(projection),
    "records_by_h": dict(sorted(hcounts.items())),
    "indexed_edges_by_family": dict(edge_counts),
    "projection_field_check": "PASS",
    "recomputed_checks": "PASS",
    "global_results_match_original": True,
    "h_results_match_original": True,
    "exceptions": exceptions,
}

(out / "PROJECTION_PROVENANCE.json").write_text(
    json.dumps(manifest, indent=2, sort_keys=True) + "\n"
)

print(json.dumps(manifest, indent=2, sort_keys=True))
print("SIZE_REDUCTION_PERCENT:",
      round(100*(1-len(compact)/len(raw)), 2))
print("CANDIDATE_DIRECTORY:", out)
