# rc.3 slice 1 — supersede in the same PR

Builder: write-prd deletes outline; sign-gate at prd deletes readiness; PRD stays until closure.
Verifier: prove.sh 20/0 (shared with later slices; this slice is prove_skills).
Challenger: write-prd without outline-delete must fail prove_skills (see negative if present).
