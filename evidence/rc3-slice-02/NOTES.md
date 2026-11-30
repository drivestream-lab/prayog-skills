# rc.3 slice 2 — fold tests, drop spec

Builder: fold_acceptance.fold_item; write-tests/write-spec/close-wave; fixture close-fold.
Verifier: prove_close.py — INIT-FOLD-001 tests land in tests/acceptance/payments/; spec gone; INIT-OTHER untouched.
Challenger: other in-flight id must remain (encoded in prove_close).
