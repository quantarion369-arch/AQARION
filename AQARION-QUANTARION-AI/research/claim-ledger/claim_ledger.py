from collections import Counter

LEDGER = [
    {"id": "AQ-DEFECT", "branch": "observable-closure", "claim": "D_Pi = 0 iff K(Im P_Pi) subset Im P_Pi", "status": "LEAN_VERIFIED", "evidence": "Recorded AQ-THM-KER-002 zero-sorry in history, not rechecked this session", "depends": [], "next": "Consolidate with refinement and periodic core"},
    {"id": "AQ-ENERGY-SM003", "branch": "observable-closure", "claim": "Energy = Frobenius norm squared of D_Pi", "status": "PROVED", "evidence": "Recorded mathematical derivation, Lean certification open", "depends": ["AQ-DEFECT"], "next": "Lean cert plus clean rebuild"},
    {"id": "AQ-CLOSURE-GAP", "branch": "observable-closure", "claim": "Max G1 = max(0, n-3) for n up to 5, census 166484", "status": "COMPUTATION_VERIFIED", "evidence": "Bounded census, finite theorem recorded as paper proved, not rechecked here", "depends": [], "next": "Consolidate proof scope"},
    {"id": "AQ-PERIODIC-CORE", "branch": "observable-closure", "claim": "Pullback-fixed equivalences are congruences on periodic core", "status": "PROVED", "evidence": "Recorded structural theorem, formalization open", "depends": [], "next": "Formalize"},
    {"id": "AQ-D22", "branch": "operator-theory", "claim": "D_d = 1/2 u_d a_d^T, D_d^2 = 0, Ke_j = e_{j-1}", "status": "PROVED", "evidence": "Recorded factorization, all-symbolic lag proof and Lean open", "depends": [], "next": "Fix Lean shift, prove lag"},
    {"id": "KSG-BASE", "branch": "kaprekar", "claim": "pi o K = T o pi, 54 reduced states, attractor 6174", "status": "COMPUTATION_VERIFIED", "evidence": "Exhaustive check zero violations recorded", "depends": [], "next": "Publication consolidation"},
    {"id": "KSG-CHAMBER", "branch": "kaprekar", "claim": "705 chambers, quotient 54, max depth 7, Jordan data recorded", "status": "COMPUTATION_VERIFIED", "evidence": "Chamber synthesis recorded, bridge theorem open", "depends": ["KSG-BASE"], "next": "Depth-Gap-Conductance bridge with separate directed vs symmetrized operators"},
    {"id": "SIXBIT-CENSUS", "branch": "boolean-hypercube", "claim": "1395 directions, 11160 flats, 2800 rank7, 8360 rank8, 0 exceptional", "status": "COMPUTATION_VERIFIED", "evidence": "Exact audit at prime 2147483629, global completeness excluded", "depends": [], "next": "Global classification, not more enumeration"},
    {"id": "SIXBIT-CIRCUIT-003", "branch": "boolean-hypercube", "claim": "Corrected verifier PASS, 61600 kernel, 22400 deletion checks", "status": "COMPUTATION_VERIFIED", "evidence": "Independent validation recorded, source binding fixed", "depends": ["SIXBIT-CENSUS"], "next": "Provenance and repo closure"},
    {"id": "CUT-SYMMETRY", "branch": "cut-polytope", "claim": "Phi 64 to Q22 rank 22, group order 322560, apex subgroup 46080, index 7, 8448 checks zero mismatch", "status": "COMPUTATION_VERIFIED", "evidence": "Signed feature checks recorded", "depends": [], "next": "Full group and circuit interpretation"},
    {"id": "TORIC-CIRCUIT", "branch": "cut-polytope", "claim": "Circuit != Markov != Graver, patterns 1^8 2^4 etc degrees 8,9,10", "status": "PROVED", "evidence": "Recorded safeguard, Markov width at least 10 recorded", "depends": ["CUT-SYMMETRY"], "next": "Markov, Graver, minimal generators"},
    {"id": "NILPOTENT-EXT", "branch": "nilpotent-extensions", "claim": "Ext1 cong Hom(H, V/MV), filtration rank formula", "status": "PROVED", "evidence": "Recorded structural result, functorial classification open", "depends": [], "next": "Functorial classification"},
    {"id": "P2-BETTI", "branch": "p2-betti", "claim": "Beta 1,14,35,35,14,1, 13447 multidegrees, 0 non-unit pivots reported", "status": "REPRODUCED", "evidence": "Byte identical rerun, source hash pinned, integral exactness OPEN", "depends": [], "next": "Audit 2 integral exactness, Groebner cert, torsion"},
    {"id": "AQ-FPR-006", "branch": "fpr-combinatorics", "claim": "N(lambda) formula and EGF, values 1,2,7,31,164,999,6841", "status": "COMPUTATION_VERIFIED", "evidence": "Independent computation recorded, novelty and Lean open", "depends": [], "next": "Novelty check and Lean"},
    {"id": "LEAN-V36", "branch": "formal", "claim": "AQ-THM-KER-002 and AQ-THM-AMB-001 zero-sorry, Layer II closed", "status": "LEAN_VERIFIED", "evidence": "Recorded checkpoint, not rechecked here", "depends": ["AQ-DEFECT"], "next": "Layer III"},
    {"id": "PHI-377", "branch": "architecture", "claim": "Phi = (Q,T,U,g,kappa,C) architecture defined", "status": "CONJECTURAL", "evidence": "Architecture only, no theorem", "depends": [], "next": "Validate math and implementation separately"},
    {"id": "ANDROID-HYPER", "branch": "hypergraph", "claim": "Experimental hypergraph architecture on A15", "status": "OPEN", "evidence": "Experimental only", "depends": [], "next": "Validated convergence and scaling"},
    {"id": "CORR-TRANSPOSE", "branch": "correction", "claim": "Koopman vs transfer transpose error corrected", "status": "FALSIFIED", "evidence": "Earlier transpose construction was transfer, not Koopman", "depends": [], "next": "Keep in retraction ledger"},
    {"id": "CORR-FINITE-INFINITE", "branch": "correction", "claim": "Finite join stability does not extend to infinite without hypotheses", "status": "FALSIFIED", "evidence": "Unrestricted version refuted", "depends": [], "next": "Keep scope"},
    {"id": "CORR-CIRCUIT", "branch": "correction", "claim": "Circuit, Markov, Graver are distinct", "status": "FALSIFIED", "evidence": "Safeguard recorded", "depends": [], "next": "Keep safeguard"},
    {"id": "CORR-REPRO-VS-EXACT", "branch": "correction", "claim": "Reproducibility does not imply exactness", "status": "FALSIFIED", "evidence": "P2 and six-bit examples", "depends": [], "next": "Keep distinction"},
]

ALLOWED = ["PROVED", "LEAN_VERIFIED", "COMPUTATION_VERIFIED", "REPRODUCED", "CONJECTURAL", "FALSIFIED", "OPEN"]

if __name__ == "__main__":
    print("Master ledger is reconstruction from available record, not fresh audit of every repo file.")
    print("Entries:", len(LEDGER))
    print("Counts:", dict(Counter(x["status"] for x in LEDGER)))
    bad_status = [x["id"] for x in LEDGER if x["status"] not in ALLOWED]
    print("Bad status:", bad_status)
    by_id = {x["id"]: x for x in LEDGER}
    bad_deps = []
    for x in LEDGER:
        if x["status"] in ("PROVED", "LEAN_VERIFIED"):
            for d in x["depends"]:
                if by_id.get(d, {}).get("status") in ("OPEN", "CONJECTURAL", "FALSIFIED"):
                    bad_deps.append((x["id"], d))
    print("PROVED or LEAN_VERIFIED depending on OPEN or CONJECTURAL or FALSIFIED:", bad_deps)
    print("OPEN and CONJECTURAL items:")
    for x in LEDGER:
        if x["status"] in ("OPEN", "CONJECTURAL"):
            print(" ", x["id"], x["branch"], x["next"])
    print("P2 status:", by_id["P2-BETTI"]["status"], by_id["P2-BETTI"]["next"])
