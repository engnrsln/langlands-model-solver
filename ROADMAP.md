# Development goals

## Product goal — explain unfamiliar data in everyday language

Help people make sense of complex data through scientifically grounded explanations. People should be able to start with a dataset alone, even when they cannot yet formulate a question. Mathematics supports measurement and testing. Language models help interpret intent and communicate findings. The reader should be able to explain the finding and its limits without knowing either tool.

Lead with what the data cover, what stands out, how large the difference is, what remains uncertain and one useful next observation. Reveal supporting numbers and source rows on demand, then the method, assumptions and replay steps. No reliable pattern is a valid finding. An unusual value alone is neither an error nor a discovery.

[Öncelikli hedefler Türkçe](ROADMAP.tr.md)

Start from the user's data and question in either order. Users choose what to study, how to interpret it, what to measure and how to present the result. They can revise the question or compare methods on the same frozen input. A new subject must not require a new menu, hard-coded nouns or the regional planning schema.

**Current boundary.** Free-text review and specific local workflows exist. The local table inspector handles flat CSV/JSON, pasted data and ten descriptive methods. Optional measurement protocols and per-row rates are available. Automated instrument collection remains outside this workflow. A model proposes a reading or a method. The user reviews its scope and local code runs supported calculations. Unsupported requests stay open with a precise reason and one useful next step. Never fill gaps with invented observations, conditions, sources or confidence.

### Shared development queue in priority order

Each item needs offline acceptance tests in Turkish and English where applicable. Keep the existing workflows available throughout.

- [ ] G0. Make comprehension the first acceptance criterion across all stages. With a file and no prompt, describe coverage and quality before asking for any necessary interpretation. After approval, link each factual statement to observations or a reproducible calculation. Reject invented numbers and unsupported causes. Test flat, contradictory and sparse data, with and without a language model. Have independent non-specialist readers restate the finding and its limits in each language. Record misunderstandings separately from arithmetic errors.
- [ ] G1. Accept an arbitrary table alongside a question. Start with local CSV and JSON, paste and preview. Preserve original names, row IDs, file hash, source, acquisition date and access permissions. Test reordered columns, Turkish decimal separators, missing headers, duplicate IDs and malformed input. No uploads without explicit consent.
- [ ] G2. Profile data before interpreting it. Report types, units, time zones, missing values, outliers, duplicates, sample coverage and ambiguous conversions. Show proposed mappings and affected rows. Test the reference case below. Cleaning must be reversible.
- [ ] G3. Let the user specify an interpretation in their own words. Preserve negations, goals, exclusions and preferred output. Review target, population, time window, units, grouping, comparator and success criterion. Ask one material question at a time. Test different requests on the same data, an unfamiliar field and an unknown condition.
- [ ] G4. Define a measurement protocol. Support direct entries, imported observations, instrument readings and derived metrics. Record sampling, calibration, precision, repeated readings and uncertainty. Require explicit units and denominators. Test instrument drift, rounding, zero denominators and missing samples. When new physical evidence is needed, provide a collection plan and wait for observations.
- [ ] G5. Make capabilities discoverable by required inputs, assumptions, outputs, supported units, validation method, cost and limits. Allow manual selection, proposed combinations and abstention. Test adding a method without changing the question screen. Never execute model-generated code or unreviewed formulas.
- [ ] G6. Run and compare approved analyses. Begin with counts, distributions, grouped statistics, rates and dimension-checked formulas. Extend to trends, anomalies, classification, hypothesis tests, forecasts, simulations and optimization as validated. Check independent reference values, incompatible methods, sensitivity to exclusions and ties.
- [ ] G7. Evaluate scientific reliability. Separate exploratory and confirmatory analyses. Record sampling bias, assumptions, effect sizes, uncertainties, alternatives and falsifying observations. Require suitable study design for causal language. Test confounding, small samples, multiple testing, leakage and cases where no interval is justified.
- [ ] G8. Return the requested narrative, table, chart or machine-readable report. Distinguish observations, derived quantities, estimates, simulations, model commentary and formal results. Link each number to rows, transformations, method version and seed. Test offline replay, redaction, changed files and source matches without supporting evidence.
- [ ] G9. Learn from independent feedback. Compare predicted and observed values in matching units, track error by context and flag dependent findings for review. Test frozen history, drift, rollback, selection of the next informative measurement and no training on examples.
- [ ] G10. Expand inputs through adapters for spreadsheets, databases, time series, sensors, documents, images, audio, maps and user-defined formats. For each adapter test provenance, extraction error, limits, permissions and unsupported content. Keep raw data distinct from inferred labels.

### Independent sample checks

- [x] G7 descriptive follow-up. Save a strict threshold, minimum per group, sampling concern, alternative explanation, number of planned checks and optional subgroup column before opening another file. Retain the original scope, units and group order. Require disjoint nonempty unique IDs. Preserve inconclusive outcomes. tests.test_followup covers exact unit conversions, strict equality, data overlap, exclusions, changed plans/results, small samples and a reversal from +3 overall to −1 in each subgroup. tests.test_guided_ui checks approval, clearing stale results and replay. desktop_check.py checks the same 190 ms difference in both languages.
- [x] G7 conditional intervals. Optional followup-v2 freezes the target population, independent random sampling declaration, fixed sizes and known measurement limits for means. Median intervals invert exact binomial tails. Mean and difference intervals use two-sided Hoeffding bounds. Apply Bonferroni across the declared family for at least 95% joint coverage under those assumptions. Keep v1 descriptive replay unchanged. tests.test_uncertainty independently sums binomial coefficients for n=2–64 and checks bounds, multiplicity, missing evidence and replay. tests.test_interval_ui checks outward display rounding. tests.test_guided_ui and desktop_check.py cover opt-in and bilingual rendering.
- [x] G7 repeated readings within independent sources. Followup-v3 locks a separate source ID. The mean and two-group difference use one equal weight per source mean after conversion. Count sources for minimums, subgroups and Hoeffding intervals. Screen support on individual readings. Keep the row estimate and source membership for replay. tests.test_clusters covers unequal replicates, duplication invariance, pooled versus source means, identity leakage, stratum membership, altered evidence and support violations. tests.test_guided_ui verifies stale sampling declarations are cleared. desktop_check.py reproduces 4 ms per reading and 6 ms per device in both languages.

- [x] G7 paired changes. Followup-v4 fixes a baseline and matches two readings per new source across two phases. One independent unit is one change. Double the individual support width for the Hoeffding bound. Missing, duplicate and invalid phases prevent a decision. Bound the effect of absent phases only for known sources with a planned count and valid support. tests.test_paired checks reordered rows, reversed direction, unit conversion, leakage, a 50-pair reference, replay and all 121 integer completions of the missing-data example. tests.test_guided_ui checks stale controls and missing rows. desktop_check.py verifies 3 ms in both languages. No subgroup splits, repeated phases, hidden sources or causal claims.
- [x] G7 nonresponse sensitivity. Followup-v5 freezes a finite population, totals per group, subset declaration and measurement limits independently of interval assumptions. Bound means, medians, group differences, equal-source estimates and paired changes including unseen sources. Preserve the observed threshold assessment separately. tests.test_coverage enumerates completions, checks strict thresholds, impossible counts, changed reports and large virtual populations (up to one trillion per group). tests.test_guided_ui and desktop_check.py verify a missing device must exceed 3 ms to keep the overall mean above 5 ms. No roster authentication, probability or selection-bias correction.
- [x] G6/G7 conditional assignment test. Followup-v6 stores yes/no/unknown design declarations, a proposed falsifying observation and an optional original allocation list. For two completely randomized fixed-size groups, match every ID and group, then enumerate the absolute difference of means under the sharp null of no effect on any unit. Count ties and report Bonferroni adjustment separately from the observed threshold. tests.test_assignment independently enumerates bit patterns, ties and unequal sizes, checks missing and switched IDs, mixed designs, tampering and abstention. tests.test_guided_ui covers unknown answers and approval. desktop_check.py verifies 2 of 70 allocations in both languages. Limit 20 units, no filters, clusters, stratification, interference or automatic causal conclusions. Declarations and chronology are unverified.

- [x] G7 cluster assignment. Followup-v7 freezes record, source and group membership before a completely randomized two-arm comparison. Enumerate assignments of whole equally weighted sources and withhold the conditional test if a record moves or source membership was not prespecified. tests.test_cluster_trial covers missing and moved records, unequal sizes, 120 tied observations and all 184,756 balanced assignments of 20 sources. tests.test_guided_ui checks stale declarations. desktop_check.py reproduces 2 of 6 assignments in both languages. Maximum 500 records, 20 sources, 100,000 roster bytes, 200,000 plan bytes. Excludes blocked designs and interference between sources.
- [x] G7 assignment within fixed blocks. Followup-v8 freezes membership and preserves both arm sizes within each block. Weight differences by assigned unit counts. In tests.test_blocked and tests.test_guided_ui check independent enumeration, ties, reversal, changed membership, cluster integrity and replay. Both desktop languages show 1/150 for the synthetic reversal. Requires independent uniform allocations within prespecified blocks, at most 20 units and 500 records for whole-source assignments. The pooled threshold remains separate. No verification of randomization or causation.

- [ ] G7 remaining validation. Evaluate dependence between sources, selection bias, incomplete reporting and causal designs. The current checks cannot establish independence, planning time, completeness of the test family or identity after relabeling. No intervals for unconfirmed designs, unexpected counts, missing measurements or breached support. Subgroups remain descriptive (2–30 categories). No sequential or causal interpretation.

### Time and paired measurements

- [x] G6 paired analyses. Fit a daily line using elapsed calendar days and screen adjacent daily changes against inclusive quartiles with 1.5 IQR fences. Compute Spearman correlation with average ranks for ties. tests.test_relationships checks leap days, gaps, reordered records, invalid pairs, constant columns, zero and negative correlations, traceable changes and table-v6 replay. Require four pairs and distinct dates for trends. Screening requires eight intervals. Flags retain the original observations. No causal, significance or forecast claim.
- [x] G8 chart subset. Select a plotted point to trace the original rows, including after local replay. tests.test_guided_ui covers chart selection and invalidation. desktop_check.py renders the bilingual synthetic example. Each click lists up to five observations sharing a pixel and counts the rest. Full records remain in the evidence view.
- [x] G8 redacted text for the ten local table methods. Replay against the loaded snapshot and preview only fixed phrases and row count bands. Suppress findings below ten eligible rows overall or in either arm. tests.test_redaction checks private fields, changed data, tampering and both languages. tests.test_guided_ui covers cancellation, exact preview, refusing overwrite and invalidation. The text cannot be replayed. Rows may repeat individuals. No anonymity or protection against linkage across reports is guaranteed.
- [x] G6/G8 daily gap sensitivity. Keep table-v6 replay. With approved limits, table-v7 stores sharp slope bounds for one reading per day between observed endpoints and suggests the missing date with the largest possible reduction in range width. tests.test_gaps compares exhaustive endpoint completions, leap day ties, a central gap, full coverage, inverted or incompatible limits, very long spans and changed settings. tests.test_guided_ui checks consent and invalidation. tests.test_redaction withholds limits and dates. No invented readings, confidence level or inference outside the observed span.
- [x] G6/G8 repeated dates. Table-v8 compares equal-day and equal-reading slopes after conversion. Report the exact extremes over all one-per-day selections with source rows. Keep repeated dates opt-in and require four distinct days. tests.test_repeats checks brute-force selection, unit conversion, reversal, duplication, gaps, reordered rows and tampering. tests.test_guided_ui checks graph access and invalidation. tests.test_redaction suppresses small day counts. Both desktop languages show +0.30 versus −1.25 ms/day. This assumes one comparable series. It cannot distinguish accidental duplicates or adjust for informative measurement times.
- [x] G6/G8 compare linear trend estimates on identical observed dates. Table-v9 computes exact least-squares and Theil–Sen slopes, retains the middle date pairs and checks which whole dates most affect least squares. tests.test_trend_compare covers direction reversal, tied and even medians, irregular dates, repeated readings, explicit refits, report edits and size limits. tests.test_guided_ui verifies both plotted directions over the same extent and invalidation. tests.test_redaction flags disagreement without dates. Requires 4–120 dates and at least five for omissions. No automatic model selection or forecast.

- [ ] Validate other sampling schedules and dependence between observations, compare nonlinear models and extend disclosure review to follow-up and planning reports. The paired analysis assumes a consistent second measurement scale.

### Local method selection

- [x] G5 table subset. Discover ten methods from a trusted local catalog. Explain eligibility, measurement scale, assumptions, outputs, limits and checks. Suggest a starting method on scoped numeric rows, combine mean with median, compare rates and abstain on ambiguous scales or excessive drift. tests.test_table_methods exercises a locally registered calculation and unknown method rejection. tests.test_guided_ui checks manual review and unavailable methods. No generated code or external requests.
- [x] G6 table subset. Count eligible readings, calculate inclusive quartiles, retain ties, compare pooled and equal-weight rates and show leave-one-out mean extremes with source rows. Verify against independent enumeration. New methods use table-v5 replay. Four readings is a presentation threshold. These summaries cannot establish statistical significance.
- [ ] Extend selection to non-table capabilities and independently validate recommendations across domains. Automatic suggestions currently use fixed descriptive heuristics.

### Measurement protocols

- [x] G4 core. Enter or import readings, save the exact input, record sampling, calibration, resolution, repeat conditions and uncertainty, and compare two readings of the same reference against a declared tolerance. Use explicit units for protocols and one positive fixed-unit denominator for per-row rates. Tests in tests.test_protocol and tests.test_guided_ui cover missing and nonpositive denominators, conversion, exact arithmetic, drift, input replay and stale settings. Protocol reports use table-v4. The review limit is 2,000 rates and a 1,500-bit common denominator.
- [ ] G4 extensions. Validate a complete collection plan before fieldwork, including missing samples by group and independent calibration records. Quantify uncertainty only with a supported model and check rounding sensitivity. No automatic drift correction or instrument communication.

### Data quality and reader checks

- [x] Record a source label, acquisition date, usage statement and optional ID column. Check duplicate and missing IDs, changes after unit normalization, ambiguous separators and ISO timestamp offsets. Flag unusual values per group without deleting them. tests.test_table_quality and tests.test_guided_ui exercise approval invalidation, v1 replay and v2 diagnostics. Dates and rights are user declarations. Full time zone rules and freshness checks remain open.
- [x] Generate a bilingual comprehension exercise for flat, sparse and conflicting readings. Run `python review_explanations.py --language tr` or `--language en` to generate a blank JSON form. A non-specialist records the finding and limitation in their own words. A separate reviewer marks whether each was understood and describes misunderstandings. Use anonymous reader and reviewer codes. Run `python review_explanations.py --score form.json`. tests.test_explanation_review checks synthetic responses only.
- [ ] Collect independent responses in both languages. No reader performance or live model comprehension result is available. Self-declared independence cannot be authenticated.

### First end-to-end acceptance case

Use the [synthetic reference table](examples/measurement-reference.csv) without choosing a domain. Ask for a median duration in milliseconds, then compare group means on the same input. Flag row 03 as missing and 06 as incompatible. Only after approval convert seconds to milliseconds and exclude those two rows. Report four of six rows, mean 275 ms, median 250 ms and B minus A mean difference +250 ms. Changing the target to mass must reopen the mapping. Neither the difference nor a model explanation establishes causation.

Target explanation after review

> Four of the six records can be used to compare durations. The two measurements in B took a quarter of a second longer on average than the two in A. One record has no value and another measures mass. With so few measurements we cannot tell whether the difference persists or what caused it. Repeating both groups under the same conditions would help check whether the difference recurs.

- [x] Independent arithmetic reference in tests.test_measurement_reference. This checks the fixture only.
- [x] Exercise the local table inspector with the reference case, changing the target before approval, asking a second question, replaying a saved report and pasting unrelated columns. tests.test_tabular and tests.test_guided_ui cover malformed inputs, changed files and repeated values.
- [x] G3 subset. Review one exact label condition and one inclusive ISO date window together or separately. tests.test_scope and tests.test_guided_ui cover both languages, ambiguous input, changed selections, leap dates, missing labels, replay and quality diagnostics within scope. Filtered reports use table-v3. Older unfiltered reports remain readable.
- [ ] Test independent reader comprehension, broader interpretation of user requests, missing metadata and ambiguous measurement scales. Date filters use calendar dates only. Multiple conditions, relative dates and time zone conversions remain open.

### Capabilities and their limits

| Capability | Use when | Scope today |
|---|---|---|
| Language interpretation | A user requests help framing a question | Optional provider, consent and user review. No authority to set evidence or verification status |
| Estimation and feedback | Measurements fit a supported estimator | Explicit forms, selected calibration workflows and assumptions |
| Experiments and hypotheses | A claim has observable implications | Five mathematical templates and free trials. Agreement is not proof |
| Langlands, sources and Lean | A relevant mathematical question or supported formal statement is present | A source match does not imply support. Lean covers only the displayed statement and assumptions |
| Regional planning and digital twins | Supplied scenarios specify comparable annual networks | Fixed-schema annual flows and budget comparisons. Digital twins remain future work |

The following tracks retain their own acceptance criteria. Their domain-specific requirements apply only to the selected capability.

## Optional capability — regional and national decision support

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

## Existing workflow milestones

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

## Mathematical research delivery and acceptance criteria

This capability supports reproducible Langlands exploration. A reader must be able to trace sources, inspect hypotheses, reproduce numerical examples and rerun each supported formal check. Open conjectures and uncontrolled model prose remain unverified.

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
