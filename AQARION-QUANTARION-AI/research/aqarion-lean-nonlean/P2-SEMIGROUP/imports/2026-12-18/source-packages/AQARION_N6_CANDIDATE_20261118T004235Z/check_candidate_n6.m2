-- AQARION n=6 candidate D3 verification
-- Input: saved D1_n6, D2_n6, D3_minimal_n6 from frozen artifact (copied paths below)
-- Output: prints only, no file overwrite of frozen dir

-- === USER: set these two paths to COPIES, not the frozen files ===
-- aqSrcDir = "/data/data/com.termux/files/home/aqarion-n6-schreyer-ISXbzvBx"
-- aqField = QQ or ZZ/2

load (aqSrcDir | "/D1_n6_" | aqFieldSuffix | "_data.m2")
load (aqSrcDir | "/D2_n6_" | aqFieldSuffix | "_data.m2")
load (aqSrcDir | "/D3_minimal_n6_" | aqFieldSuffix | "_data.m2")

-- Saved matrices are expected as aqD1, aqD2, aqD3Minimal
assert(numColumns aqD1 == 27)
assert(numColumns aqD2 == 105)
assert(numColumns aqD3Minimal == 189)
assert(aqD1 * aqD2 == 0)
assert(aqD2 * aqD3Minimal == 0)

-- === Candidate construction ===
-- Three groups, total 189. Each candidate is a vector in source(aqD2).
-- Group A: 24, degree 10, n*(n-2) family
-- Group B: 120, degree 13, 6*binomial(6,3) family
-- Group C: 45, degree 16, 3*binomial(6,4) family
-- The explicit coefficient patterns are loaded from
-- candidate-column-ledger.json translated to M2 below.
-- Placeholder structure: aqCandCols = list of 189 vectors.
-- Fill this list from the ledger; do NOT hand-type 189 columns.

-- aqCand = map(source aqD2, , entries transpose matrix aqCandCols)
-- assert(isHomogeneous aqCand)
-- assert(aqD2 * aqCand == 0)
-- print("CANDIDATE_COLUMNS"); print(numColumns aqCand)
-- print("CANDIDATE_DEGREES"); print(tally degrees source aqCand)
-- print("CANDIDATE_IN_KERNEL"); print(aqD2 * aqCand == 0)

-- === Independence mod m ===
-- aqCandModM = aqCand ** (ring aqD2 / ideal vars ring aqD2)
-- print("CANDIDATE_RANK_MOD_M"); print(rank aqCandModM)
-- assert(rank aqCandModM == 189)

-- === Generation: compare with archived kernel ===
-- aqKerD2 = kernel aqD2
-- assert(isSubset(image aqCand, aqKerD2))
-- assert(isSubset(aqKerD2, image aqCand))
-- print("CANDIDATE_GENERATES_KERNEL"); print(true)
-- print("DEGREE16_COUNT"); print(45)
