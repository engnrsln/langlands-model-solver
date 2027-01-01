# Development goals

## From local studies to national decision support

- [x] 1. Domain-neutral question review. Retain the original problem, ask for missing context and require approval. See tests.test_research. Live interpretation quality remains unknown.
- [x] 2a. Local planning tables. Round-trip equivalent CSV and JSON inputs, reject duplicate cells, incomplete coverage and conflicting units. tests.test_planning uses synthetic data only.
- [ ] 2b. Add reviewed spreadsheet and database adapters. Check formula provenance, schema parity, read-only access and streaming limits before handling large datasets.
- [ ] 3. Profile arbitrary variables, units, missing values, freshness and sources. Require user mappings and test ambiguous conversions. Current tables use fixed fields and explicit units.
- [x] 4a. Directed annual capacity networks. Test isolated regions, a transit region and capacity bottlenecks in tests.test_planning. Lossless flows by resource only.
- [ ] 4b. Couple sectors using explicit dependencies. Test water/energy feedback against independently calculated balances and reject unresolved cycles. Do not infer causation from correlation.
- [ ] 5. Review model alternatives, parameters, constraints and expert sign-off. Require dimension checks and reject unsupported relationships. The first solver has fixed equations.
- [ ] 6. Add stock transitions, construction delays and shared shocks. Test conservation across years and seeded replay. Annual balances currently reset each year.
- [x] 7a. Compare supplied alternatives under a common budget. Test infeasibility, dominance, ties and independent scenario totals. Only supplied plans are ranked.
- [x] Open verified table structures from the bilingual guide and export scenario evidence. tests.test_guided_ui checks approval and invalidation. tests.test_planning compares 500 small networks with exhaustive minimum cuts and runs 29,160 synthetic rows across 81 fictional regions. No real national inferences.
- [ ] 7b. Generate candidate investment portfolios with explicit service and equity constraints. Match exhaustive enumeration on small cases and report solver gaps.
- [ ] 8. Link reviewed geographic layers to region IDs. Test coordinate reference systems, boundary versions and unmatched areas before using maps.
- [ ] 9. Backtest against held-out historical periods and naive baselines. Check release dates, leakage, uncertainty coverage and errors by region.
- [ ] 10. Estimate the value of additional observations. Test recommendation changes against measurement costs and independent outcomes.
- [ ] 11. Pilot a city and a region with versioned, licensed data. Require independent engineering review and publish error bounds before operational use.
- [ ] 12. Scale to national networks. Reconcile regional totals with independent national series across sectors and benchmark time and memory. Synthetic examples cannot validate a national twin.
- [ ] 13. Monitor revisions and drift. Require audit logs, approval of proposed policy changes and rollback tests. No automatic deployment of recommendations.

## Problem-led research

- [x] Review a domain-neutral model interpretation before requesting an answer or opening a local plan. tests.test_research and tests.test_guided_ui exercise verbatim grounding, ambiguity, consent, revised questions and empty measurement fields using simulated replies. Semantic accuracy and live provider behavior remain unmeasured.

- [x] Propose an editable starting point from the user's own question. Test Turkish and English forecasts, explicit formulas, ambiguity, goal overrides, retained context, practice isolation and feedback replay in tests.test_research. Local rules cannot infer missing measurements.
- [x] Connect question entry, review, hypothesis and required observations to the Tk guide and five notebook templates. Confirm before opening a template or contacting a model. Test backtracking, language selection and the complete feedback loop. Compare up to 12 named numeric alternatives against one observation. Text-only explanations remain unranked.
- [x] Generate next-term hypotheses from ordered observations. Test constant difference, second difference, ratio, repeated blocks and abstention in tests.test_patterns. Freeze the rule before an independent observation and require its source. No general rule is established.
- [x] Investigate missing conditions after mismatches. tests.test_history checks unknown answers, comparable inputs, exclusions and unchanged originals. New scope requires explicit consent. A changed condition is not a causal finding.
- [x] Minimize x/y counterexamples in the approved integer box [−10,10] by absolute sum then lexicographic order. tests.test_minimum checks sign and denominator constraints. Extra text conditions and unconfirmed searches abstain. No minimality outside this box.
- [x] Draw the selected component of explicit dependencies and show trial IDs, source method, answers and transitive review flags. tests.test_history and tests.test_experiment_ui check graph layout and review propagation. No links inferred.
- [x] Compare named rules on identical contexts and supplied observations in All records. Tests cover two coefficient bounds, disagreement, separate answers and exclusion of unrelated inputs. Applicability is for the reviewer to decide.
- [x] Compare subsequent mismatch yield for the suggested group versus the first eligible group using a chronological two-thirds split. tests.test_evaluation checks a six-trial synthetic fixture, no lookahead and missing coverage. No prospective evidence of improvement.
- [x] Retry supported linarith failures once with explicit nonnegative squares and the original time budget. tests.test_lean_retry checks identical statement binders, axiom filtering, failed attempts and timeout reporting. Lean 4.24.0 accepted x^4 ≥ 0 over integers on retry. No fallback for field_simp or unsupported syntax.
- [x] Replay new local-v1 trials from saved inputs and observations. tests.test_replay covers A–E, free comparison, manual, sequence, offline source reuse and drift detection. tests.test_experiment_ui confirms the stored row stays unchanged. Unversioned rows remain readable but cannot replay.
- [x] Search only the first 4–100 user-supplied values, test 1–10 withheld values and store exact gaps. tests.test_experiment_ui exercises 36 versus 37. Independence is declared by the user and cannot be authenticated.
- [x] Score previously issued threshold forecasts against user-confirmed independent observations with Brier score, bin counts and Wilson 95% intervals. tests.test_evaluation covers revisions and exclusions. No real validation cohort available here. Intervals assume independent cases.

## Next milestones

### P0 · Guided research loop
- [x] Import LMFDB curve inputs and user-selected newform coefficients into experiments with source review, explicit consent, bounded requests and offline mocks.
- [x] Suggest A–E from Turkish or English free text. Explain the selection and abstain when ambiguous. Never supply missing assumptions or outcomes.
- [x] Use non-example history to propose one follow-up based on gaps, unknowns and discrepancies. Show the reason and let the user decide.
- [x] Link experiments explicitly, record user-refuted assumptions and mark direct and transitive dependents for review without rewriting historical outcomes.

### P1 · Computation and data
- [x] Count affine and homogeneous projective hypersurfaces over prime fields. Test xy=1 and XZ=Y² at 2, 3, 5, 7, reject mixed degrees and fall back to manual counts outside scope. Limits · 4 variables, 24 terms, exponents ≤12, primes ≤2003, 600,000 term evaluations per trial. No smoothness or zeta inference.
- [x] Test exact quadratic integrality by trace and norm. Check the golden ratio, i/2 and equivalent radicals in tests.test_quadratic. Rational a,b and integer |d| ≤ 10⁶ only. No higher extensions.
- [x] Find independent rank evidence on nonsingular short integral curves with |x| ≤ 10,000. Test y²=x³−2 at (3,5), torsion-only search, singular rejection and discrepancies. Nonintegral x(2P) yields rank ≥1 by Nagell–Lutz. No upper bound or exact rank certification.
- [x] Probe Riemann zeta from an off-line seed. Test convergence near 14.134725i, nonconvergence and precision disagreement. Newton at 35/60 digits, 14 steps, radius 1, open critical strip, 0 < t ≤ 100. Residual and drift are diagnostics only. No certified zeros or exhaustive exclusion.
- [x] Chart UTC months and filter by theorem. Test offset crossing a month boundary, denominator including inconclusive trials, pending and example exclusions, and Tk tab rendering. Only months with eligible records appear.
- [x] Round-trip JSON and CSV snapshots with links, examples, Unicode and refutations. Test user cancellation, duplicate skips and transaction rollback on conflicting IDs. Up to 8 MB and 10,000 rows, CSV field limits apply. Schema validation cannot authenticate imported conclusions.

### P2 · Release and external validation
- [ ] Exercise live OpenAI and Anthropic configurations with authorized credentials. Require a nonempty reply to the isolated 16-token probe on each authorized model, recording exact compliance separately. Both key variables are absent. tests.test_external_checks uses mocks only.
- [ ] Independently verify a pinned gln build with adequate hardware and trusted inputs. Check the source digest, index, revision, clean tree, Lean 4.34.1, axiom lists and separate full kernel replay. All 29 source entries match the local Challenge.lean. No trusted solution build here. See resource limits below.
- [x] Build and smoke-test Windows, Linux and macOS packages on their target platforms. Require successful extraction, Tk startup, 29 indexed declarations and both notebook languages on each host. Linux passed locally. [GitHub Actions run 52959438268](https://github.com/engnrsln/langlands-model-solver/actions/runs/52959438268) passed on all three hosts at cf61d8f and produced three artifacts. These ZIPs require Python, Tk and requirements.txt.

## Experimental evidence

- [x] Save confirmed local trials as JSON in atomic SQLite transactions. Skip damaged rows and separate examples from statistics.
- [x] Compare five scoped predictions with independent observations. Test finite-field counts, polynomial factors, coefficient bounds, zeta reciprocity and rational integrality.
- [x] Expose bilingual guided forms and report per-theorem frequencies, unknown assumptions and user-classified discrepancies. A match is not a proof.

## Feedback-driven state estimation

- [x] 1. Group regression tests under tests/ and keep unittest discovery working.
- [x] 2. Separate present counts, past balances, forecasts, risk and classification. Check counting assumptions and flag residuals.
- [x] 3. Estimate totals by stratified sampling and visibility with explicit uncertainty.
- [x] 4. Compute exact discrete risks, correlated simulation, conditional damage and probabilistic classes with unseen diversity.
- [x] 5. Capture offline observations and sensor conditions. Learn visibility, forecast and label corrections from independent feedback. Target informative measurements.
- [x] 6. Connect the Turkish workflow to the local engine. Document scope, test replay and preserve mathematical proof boundaries.

## Reliability
- [x] Restrict formula syntax and parameter ranges. Test invalid input and numerical examples.
- [x] Preserve conclusions and reinterpretations. Reset derived data on edits. Validate claim labels.
- [x] Move network calls and external commands off the Tk event loop. Support separate comparison providers.
- [x] Add an optional Lean 4 arithmetic check.
- [x] Automate isolated Lean and Mathlib arithmetic setup with a post-install check.
- [x] Verify integer comparisons and polynomial identities with generated Lean code and axiom reports.
- [x] Check structured step claims automatically with bounded local Lean runs and separate per-step evidence.
- [x] Test desktop layouts, local Ollama and live LMFDB. Document versions and add screenshots. Remaining hosted checks are tracked below.
- [x] Add cancellation, bounded subprocess resources and regression fixtures for malformed sessions.

## Research milestones
- [x] Verify linear and nonlinear inequalities with explicit sign assumptions using linarith and nlinarith.
- [x] Verify rational identities under explicit nonzero denominator hypotheses and report conditional results separately.
- [x] Verify exact rational comparisons and polynomial identities with constant nonzero denominators.
- [x] Pin a reviewed gln revision and check licensing. Index statement names, hypotheses, source links and dependencies. Distinguish axioms from checked proofs.
- [x] Retrieve matching statements with citations. Test retrieval against a curated set including unrelated questions.
- [x] Run isolated Lean checks on formalized statements. Audit assumptions and bind each result to its exact statement and toolchain.
- [x] Add bounded exact counterexample searches and user-selected second-model critiques.
- [x] Add LaTeX rendering and interactive L-function plots with normalization, precision and data provenance.
- [x] Publish benchmark problems with known outcomes. Track schema validity, false proof claims and citation accuracy separately.

### First source lookup milestone
- [x] Link six proposition definitions at a pinned Apache-2.0 revision. Test English and Turkish keywords, irrelevant queries and report integration.
- [ ] Expand coverage with a Lean environment export and evaluate precision against independently labeled questions.

## Delivery queue and acceptance criteria

The release goal is a reproducible Langlands exploration workflow. A reader must be able to trace sources, inspect hypotheses, reproduce numerical examples and rerun each supported formal check. Open conjectures and uncontrolled model prose remain unverified.

1. [x] Number theory. Check small natural primality, divisibility, congruence, remainders and general divisibility identities. Test true, false and malformed inputs in Lean.
2. [x] Evidence. Include the theorem, assumptions, axiom list, toolchain, Mathlib revision and reproducible command in the evidence. Check in a separate bounded process. Reject incomplete proofs.
3. [x] Source indexing. Add a Lean environment exporter for declarations, types, dependencies, axioms and source locations. Test on a controlled fixture before using a reviewed gln checkout. Keep unbuilt statements clearly marked.
4. [ ] Retrieval. Link relevant definitions to reports and prompts, measure ranking, include negative queries and obtain independent relevance labels.
5. [x] Evaluation. Publish a runnable fixture suite reporting JSON validity, unsupported proof claims and citation quality independently. Keep offline results distinct from live model scores.
6. [x] Visual exploration. Render supported formulas and plot a normalized L-function with interactive ranges, a documented numerical method and precision checks.
7. [x] Resilience. Test interrupted work, stale results, malformed sessions, bounded external commands and provider failures. Preserve prior state on invalid input.
8. [x] Release checks. Exercise desktop controls and representative workflows, capture screenshots, check LMFDB and installed providers, document dependencies and any missing credentials. Recheck the full suite and published branch.

### Source and benchmark evidence
- [x] Export fixture and real Mathlib declarations with dependency and axiom classification on Lean 4.24.0. Add nine source summaries and 327 source-only links at gln revision 9924a353b78b2920c20fdf585ae0e302d6206451.
- [ ] Audit a separately built gln checkout on its own Lean 4.34.1 toolchain. Require source review and a compatible environment before importing project code. The managed verifier does not load it.
- [x] Local benchmark results were 10/10 top references, 2/2 correct abstentions, 6/6 true proofs accepted and 0/6 false proofs accepted. The examples are internally curated.
- [x] Generate a bilingual worksheet without retrieval results and score top-one precision, abstentions and positive MRR@3. tests.test_review_questions checks incomplete forms, invalid lines and synthetic scoring.
- [ ] Record independently judged natural-language relevance. Require provenance, a separate reviewer and judgments for all 12 questions, including negative queries, on the pinned source. No such completed worksheet has been supplied. External clause associations cover identifiers only. Keep offline fixtures separate.

### Desktop and service evidence
- [x] Linux Xvfb smoke test at 1200×760. Verified visible buttons, cancellation and stale-result suppression, formula preview, source lookup and graph rendering. Added screenshots.
- [x] Checked the live LMFDB 11.a1 response and mocked four model APIs, including timeout paths.
- [ ] Live OpenAI and Anthropic checks require credentials. No hosted credentials were present in the managed environment.

### Independent validation tools
- [x] Add a pinned-checkout guard and JSONL export command for a prebuilt trusted gln environment. Reject revision and toolchain mismatches.
- [x] Add external judgment import and metrics for top-source precision, abstentions and overall accuracy.

### Local provider results
- [x] Run Ollama 0.40.26 and SmolLM2 135M on 12 public prompts. Unconstrained output passed 0/12 schema checks. The one-step schema passed 12/12 and retained all 12 claims. Reasoning errors persisted. This is a format regression check only.
- [x] Check all published source and documentation files against local Git blob hashes. Confirmed 35 text files at f6771bf.
- [x] Final Linux run at f6771bf passed all 55 tests, including managed Lean integration. Both published PNGs matched the desktop captures.

### External statement audit and retrieval

- [x] Compare MIT source locations with the pinned gln file. All 29 Results names and lines agree. The two upstream commits differ only in README.md.
- [x] Check both MIT challenge export digests and extract direct type constants from Lean 4.34.1 metadata. All 29 selected challenge bodies refer to sorryAx. This is a statement index, not solution replay.
- [x] Test exact-name retrieval on 259 external, machine-labeled clause associations. The source baseline returned 256 exact sets. The exported-type fallback recovered the remaining three top results. One returned an extra theorem. The same data informed the fallback, so this is a regression score.
- [x] Group inherited type_of% matches under the originating statement while keeping links visible. Test mixed source and export queries, Turkish provenance and the pinned external CSV. Exact sets now agree on 259/259 identifiers. Only the nine indexed definitions enter the separate natural-language review.
- [x] Test the Custom API transport with live newline-delimited JSON from a local Ollama server. The response was nonempty but did not follow the exact OK instruction.
Resource note. Independent full solution build and replay remain outside this instance's capacity. The MIT record reports 12.2 GB compressed solution data and 105–135 GB for kernel checking. This instance has 8 GiB RAM and a 7.9 GiB filesystem.

- [x] Linux regression suite with the statement inspector, fallback lookup and streaming adapter passed 63/63 tests.
