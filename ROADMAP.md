# Development goals

## Reliability
- [x] Restrict formula syntax and parameter ranges. Test invalid input and numerical examples.
- [x] Preserve conclusions and reinterpretations. Reset derived data on edits. Validate claim labels.
- [x] Move network calls and external commands off the Tk event loop. Support separate comparison providers.
- [x] Add an optional Lean 4 arithmetic check.
- [x] Automate isolated Lean and Mathlib arithmetic setup with a post-install check.
- [x] Verify integer comparisons and polynomial identities with generated Lean code and axiom reports.
- [x] Check structured step claims automatically with bounded local Lean runs and separate per-step evidence.
- [ ] Test desktop layouts, provider compatibility and LMFDB against live services. Document versions and add screenshots.
- [ ] Add cancellation, bounded subprocess resources and regression fixtures for malformed sessions.

## Research milestones
- [x] Verify linear and nonlinear inequalities with explicit sign assumptions using linarith and nlinarith.
- [x] Verify rational identities under explicit nonzero denominator hypotheses and report conditional results separately.
- [x] Verify exact rational comparisons and polynomial identities with constant nonzero denominators.
- [ ] Pin a reviewed gln revision and check licensing. Index statement names, hypotheses, source links and dependencies. Distinguish axioms from checked proofs.
- [ ] Retrieve matching statements with citations. Test retrieval against a curated set including unrelated questions.
- [ ] Run isolated Lean checks on formalized statements. Audit assumptions and bind each result to its exact statement and toolchain.
- [x] Add bounded exact counterexample searches and user-selected second-model critiques.
- [ ] Add LaTeX rendering and interactive L-function plots with normalization, precision and data provenance.
- [ ] Publish benchmark problems with known outcomes. Track schema validity, false proof claims and citation accuracy separately.

### First source lookup milestone
- [x] Link six proposition definitions at a pinned Apache-2.0 revision. Test English and Turkish keywords, irrelevant queries and report integration.
- [ ] Expand coverage with a Lean environment export and evaluate precision against independently labeled questions.

## Delivery queue and acceptance criteria

The release goal is a reproducible Langlands exploration workflow. A reader must be able to trace sources, inspect hypotheses, reproduce numerical examples and rerun each supported formal check. Open conjectures and uncontrolled model prose remain unverified.

1. [ ] Number theory. Check small natural primality, divisibility, congruence, remainders and general divisibility identities. Test true, false and malformed inputs in Lean.
2. [ ] Evidence. Include the theorem, assumptions, axiom list, toolchain, Mathlib revision and reproducible command in the evidence. Check in a separate bounded process. Reject incomplete proofs.
3. [ ] Source indexing. Add a Lean environment exporter for declarations, types, dependencies, axioms and source locations. Test on a controlled fixture before using a reviewed gln checkout. Keep unbuilt statements clearly marked.
4. [ ] Retrieval. Link relevant definitions to reports and prompts, measure ranking, include negative queries and obtain independent relevance labels.
5. [ ] Evaluation. Publish a runnable fixture suite reporting JSON validity, unsupported proof claims and citation quality independently. Keep offline results distinct from live model scores.
6. [ ] Visual exploration. Render supported formulas and plot a normalized L-function with interactive ranges, a documented numerical method and precision checks.
7. [ ] Resilience. Test interrupted work, stale results, malformed sessions, bounded external commands and provider failures. Preserve prior state on invalid input.
8. [ ] Release checks. Exercise desktop controls and representative workflows, capture screenshots, check LMFDB and installed providers, document dependencies and any missing credentials. Recheck the full suite and published branch.
