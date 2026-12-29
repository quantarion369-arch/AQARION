# AQARION research status — 2026-12-29

Status note for main AQARION repository. Labels: P = written proof, assistant-written/audited in-session, not human-refereed; P conditional = P modulo named prior-P; CV = computationally verified, exact scope stated; FV = Lean/Coq kernel-checked; CONJ/OPEN/DISP as stated. No novelty claim. Finite audits are not proof.

## Repository routing (James instruction, 2026-12-29)

All work pushed, not only committed: Lean to AQARION-LEAN, API/software to Aqarion-Fastapi, remaining/main research to AQARION main. Inventory/audit before pushing; do not blind-push backups, logs, build artifacts, or secrets.

## Pushed this session (device receipts pasted by James)

- Aqarion-Fastapi `fe94294` "Add GAP history encoding regression", pushed `f5dc677..fe94294 main -> main`, PUSH_EXIT:0, clean. Files: `scripts/gap/history_encoding_regression.g` (sha256 `3a06c7ea…82d`), `.out` (`e1f89df5…79e`), `README.md` (`f03d0678…d4d`), `SHA256SUMS`; checksum verification 3/3 OK from `scripts/gap/`.
- AQARION-LEAN `4edb818` "Add AqarionCount Lean and Coq sources", pushed `c6754bb..4edb818 main -> main` after rebase onto 8 remote P2 endpoint commits, PUSH_EXIT:0. Sources only: `counting/AqarionCount.lean` (22 lines, sha256 `c963727a…2af`), `counting/AqarionCount.v` (15 lines, `13d09045…dec`), no sorry/admit/Admitted/Axiom found by grep. Coq build artifacts (`.aux/.cache/.glob/.vo/.vok/.vos`) remain local, untracked, not pushed.
- Main AQARION local checkout at inventory: clean, HEAD `97b81ac` "Add AQARION public research portal", origin `quantarion369-arch/AQARION`. This note is prepared for push there; push receipt not yet recorded in this note.

## GAP / Digraphs software regression (CV, exact scope)

Device: Termux, GAP 4.16.0, Digraphs 1.16.0 (bundled Bliss 0.73), Digraphs module sha256 `d1d47e66…c85`; IO 4.11.0 (`io.so` sha256 `8c4f95ef…4ad`), ORB, DATASTRUCTURES, Digraphs all `LoadPackage=true` on 2026-12-29. Initial IO load failure 2026-12-28 superseded; repair mechanism not established from pasted output.

Regression PASS 7/7, `REGRESSION_RESULT=PASS`: coloured graph isomorphism under relabelling, canonical equality, non-isomorphic distinction, AQARION history-encoding isomorphism (discrete -> {{1,2},{3}} -> {{1,2,3}}; states colour 1, stage blocks colours 2/3/4, membership arcs state->block), history canonical equality under reversed relabelling, changed membership arc detected, changed stage colour detected.

Scope boundary: finite software regression for explicit test instances. It does not prove the general history-encoding theorem (P separately, 2026-12-27), does not test joint (T,H) encoding, and is not formal verification. FastAPI Python suite not run on phone (no pytest module, no venv; Python 3.13.13) — not failed, not passed.

Independent Bliss vs qh mask-canon cross-check designed 2026-12-29 (groupings not raw keys; exhaustive labelled strict chains m=2..6, 18,970 histories; K2 authoritative), not yet run. PASS would be CV implementation cross-check at m<=6 only.

## Two-cycle profile frontier (viii)

Necessity of exact cap (viii) remains CONJ/OPEN — do not cite as proved. Sufficiency below cap OPEN.

Closed/narrowed, P or P conditional on named prior-P (finite-horizon, voltage-GCD, chain-G, word classification/C1, H-form), not refereed/FV:
- L_BB P; R3 seam and (T) tail-rank P conditional; word classification P conditional (main/dual-only DISP).
- L_JC leg closed P conditional: Lemma R P conditional, both-middle (8p,10p) J=1 P conditional, CV 1,929,010 pairs maxJ=1.
- Small-S P; B-endpoint/B_flank P conditional. R2 flank Cross-endpoint P conditional; scaled small-step P; Good-c ge<w<2ge and w>2ge,N_A=1 P conditional.
- IR interior centre j>=4, j<m P conditional; IR-chan centre j<m closed all j P conditional; j=3 and exc centre/centre P conditional. Morning flank epsilon-periodicity DISP, replaced by one-jump epsilon-star P conditional.
- m-unequal gu-ratio P (no such pair); distance-2 audit repaired P conditional.

Remaining CONJ/OPEN exactly: (i) j>m centre c*!=c word-invalid form, including flank m=3 j>=4 dependency; (ii) flank/flank m=3 opposite-epsilon explicit main family + dual/interior; (iii) gu-equal m-unequal phi/defect-fibre form; (iv) R2 Good-c w>2ge, N_A>=2, j>=2. Wider CV a<=2000: 237,069,090 diff-delta chan pairs, no counterexample; CV is not proof.

## qh finite-history thread

m=8 set equality receipted 2026-12-27: exported map/criterion JSONs byte-identical 23,547 bytes, sha256 `3ebffef5…a733`, 651 unique entries each, symdiff 0; comparator EXACT SET EQUALITY True, EXIT:0. Exact scope: exported/canonical sets under script definitions. Coverage gate is load-bearing (651 is gated count; unrestricted larger, not computed). General two-level equality, unrestricted coverage, source independence, novelty remain OPEN/unestablished pending admissible-chain enumeration source freeze/inspection (two_level_check.py lines <32) and comparator/export closure. Do not expand to m=9 yet.

## Gates outstanding (no new phone block in this note)

- qh admissible-enumeration source closure (highest).
- compare3 m=7 Termux block sent 2026-12-22, expected 217/217, output not recorded.
- Lean L14 LayerEdge block sent 2026-12-21, hash-gated on L13 `537b9fc2…be08`, output not recorded. Depth theorems not FV.
- Debian Lean-pin inspection output not recorded; no deletion authorized.
- Theorem set 2026-12-26 must not be posted as-is (stale sections, later corrections); original preserved, dated correction/supersession exist.
- AQ-TWOE article v2 is posting text; v1 preserved, do not post.

## Claim discipline

No overclaims, no fabrication. Separate P / P conditional / CV exact scope / FV / CONJ / OPEN / DISP. Credit prior work (Kent-Shah, Freese/monounary congruences, Jakubikova-Poschel-Radeleczki principal congruences, Paige-Tarjan-Bonic, splitting-tree histories, voltage graphs, Kruskal/bottleneck); pair-orbit generation and canonical labelling are established foundations, not AQARION novelty. Novelty unestablished; MathSciNet/zbMATH gap remains.

## Receipt addendum 2026-12-29

FastAPI tests: 12 passed in 0.47s on Termux with fallback fastapi 0.95.2 / starlette 0.27.0 / pydantic 1.10.27 (pyproject modern pydantic-core has no Android wheel and Rust build failed); TEST_EXIT:0. Main-repo root pytest collection had 14 errors under wrong-repo invocation, not a FastAPI result.
