# Langlands Solver Pro

Explore mathematical questions with Langlands-inspired prompts, local arithmetic and external data. Inspired by [constantterm/gln](https://github.com/constantterm/gln). The application does not import its Lean proofs. Prompts guide the model and cannot guarantee that it follows the framework.

**Educational software.** Model explanations and status labels are unverified. Lean results apply only to the displayed formal statements. Numerical examples cannot prove a conjecture.

## English and Türkçe

Select **English** on the opening goal screen. Choose **Estimate a quantity**, select a question and click **I have nothing yet, guide me** to load an example. Use **New study** to return to language selection. Turkish is the startup default.

Both languages use the same forms, local calculations, uncertainty rules and feedback file. The application translates its own prompts and results. User-entered series names, conditions, class labels, model responses and raw tool output keep their original text. Use identical series names, conditions and category definitions to reuse calibration across languages.

| Türkçe | English |
|---|---|
| Şu an kaç tane var? | How many are there now? |
| Ne kadarı açıklanamıyor? | How much is unexplained? |
| Birkaç ölçümden toplamı tahmin et | Estimate a total from a sample |
| Görünmeyenleri hesaba kat | Account for hidden items |
| Yarın ne olabilir? | What could happen tomorrow? |
| Ortak bir olay riski nasıl değiştirir? | How does a shared event affect risk? |
| Koşullar zararı nasıl etkiler? | How do conditions affect damage? |
| Hangisi daha olası? | Which class is more likely? |
| Kaç farklı tür olabilir? | How many species might there be? |

## Basit modda ilk araştırma

Açılışta **English** ile İngilizceye, **Türkçe** ile Türkçeye geçebilirsin. Yeni araştırma başlattığında dil seçimi tekrar görünür. İki dil aynı hesapları ve geri bildirim dosyasını kullanır.

**Bir miktarı tahmin et** altında sayım, kayıp, örnekleme, görünürlük, tahmin, risk, zarar, sınıf ve tür sayısı seçenekleri var. [Örnekler, geri bildirim ve cihaz kayıtları](docs/estimation.md) hesapların kapsamını açıklar. Uygulama kodu `estimation/`, regresyon testleri `tests/`, örnek kayıtlar `examples/` altındadır.

Uygulama hedef seçimiyle açılır. Örnek akış için **Bir miktarı tahmin et** ve ardından **Hiçbir şeyim yok, bana yol göster** düğmelerine bas. Örnek değerleri inceleyip devam et. Koşullar için **Bilmiyorum** seçilebilir. Bu durumda güven düşer ve ilk öneri açık kalan soruya döner.

- Örnek ölçümler 12, 15 ve 18 için tahmin aritmetik ortalama olan 15’tir. Gösterilen 12–18 yalnızca gözlenen aralıktır. **Gerçek sonucu gir** ile 18 kaydedildiğinde gerçek değer eksi tahmin 3 olur. Fark sonucu yeniden incelemeye açar. Girdi çürütüldüğünde ona bağlı hesap ve sonuç da işaretlenir.
- İddia ve karşı örnek akışında `n^2 > n` denenebilir. Yerel tarama 1–100 arasındaki tam sayılarda ilk karşı örnekte durur. Tanımsız noktaları atlar ve sayar. Özel koşullar kendiliğinden filtreye dönüşmez. Başka bir aralık veya yalnızca asal sayılar için teknik ayrıntılardan **İddiayı çürütmeye çalış** seçilir.
- **Neden bu sonuç?** altında gerekçe, kanıtlar, kaynak arama ve teknik ayrıntılar bulunur. Serbest metinlerde yerel denetim yapılamazsa sonuç açık kalır. Model çağrıları isteğe bağlıdır. Uzman raporundaki yorumlar yerel güven düzeyini değiştirmez.
- **Kaydet ve karşılaştır** girdiyi, koşulları, yerel sonucu ve gözlemi cihazda düz metin olarak `~/.langlands-solver/feedback.jsonl` dosyasına ekler. Hassas bilgi girmeyin. Otomatik model eğitimi yapılmaz. Basit modun Markdown kaydı ile Uzman modunun raporu ayrı dışa aktarılır.
- **Uzman modu** önceki araçları açar. **Basit moda dön** ile araştırmaya devam edilir. Linux’ta Türkçe harfler bozuk görünüyorsa sistem Python’ı ve Xft destekli Tk ile başlatmayı deneyin.

## Değişiklik ve test özeti

İlk ekrandaki araç kalabalığını azaltmak için altı aşamalı akış eklendi. Karar ve hesap kuralları `guided_flow.py` içinde, Tk ekranları `guided_ui.py` içinde yer alır. İki mod aynı yerel karşı örnek taramasını kullanır. Yeni bağımlılık yoktur.

`python -m unittest -v` tüm testleri çalıştırır. Tk pencere testleri için masaüstü veya `xvfb-run -a python -m unittest -v` kullanın. `python desktop_check.py` ayrıca uzman düğmelerini, iptali, kaynakları ve grafikleri sınar.

## Quick start

Use Python 3.10+ with Tk and a desktop display. On Debian or Ubuntu install python3-tk if missing.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python langlands_solver.py
```

On Windows activate with `.venv\Scripts\activate`. Open **Uzman modu**. Choose OpenAI or Anthropic and enter an available model ID and key, or start Ollama with a locally installed model. Custom API sends JSON with prompt and model. It accepts a response or text field, a report object, or newline-delimited response chunks up to 2 MB total. Bağlantıyı sına makes a real request.

## Try an example

1. Choose Problemi düzenle and enter “For a weight 2 normalized holomorphic cuspidal newform of trivial character, explain the good prime bound at p=7. Use n for p.”
2. İddiayı parçala requests JSON steps with explanations, formulas, claim labels and a conclusion. Malformed responses remain visible as raw text. Geçmiş shows recent excerpts.
3. Set Parametreler to n=7, k=2 and ε=0.01. Try Formülü işle with `2*n^((k-1)/2)`. The expected bound is approximately 5.2915. The plot illustrates the formula and does not check whether a prime divides the level.
4. Otomatik hesap evaluates locally. Formül döngüsü sends the examples and problem to the selected model for interpretation. Adımları düzenle accepts the same JSON format as İddiayı parçala. MD dışa aktar includes the conclusion and latest loop.
5. Try LMFDB sorgusu with `11.a1`. Suggestions use up to three candidate conductors extracted from the problem. Modelleri karşılaştır sends the problem to two configurations.

Arithmetic supports n, k, epsilon or ε, decimal numbers, parentheses and + - * / ^. Complexity and exponent limits apply. Functions, nested powers, assignments and general LaTeX are unsupported.

## Optional local tools and privacy

- Lean 4 on PATH checks a single small natural-number sum or product such as `2 * 3 = 6` using a generated example and decide. This check says nothing about the rest of the report.
- SageMath on PATH executes local code with your account privileges. Run only trusted code.
- Use trusted endpoints and HTTPS for remote services. Model requests may incur charges. LMFDB receives labels or candidate conductors. Sessions store plaintext problems, history and reports. The API key field is excluded. Treat exported Markdown as untrusted text.
- Run `python -m unittest -v` for offline checks. The local Lean integration test skips when Lean is absent.

## Türkçe

Langlands kavramlarıyla matematiksel keşif için deneysel masaüstü aracı. Model yanıtları ve varsayım etiketleri doğrulanmamıştır. Lean, girilen tam sayı ve rasyonel sayı karşılaştırmalarını ve polinom özdeşliklerini denetleyebilir.

[Development roadmap](ROADMAP.md) · MIT License

## Offline source lookup

Use Edit Problem, enter “How do Frobenius and Hecke data match?” and click Find Sources. The local keyword index ranks up to three related definitions. It supplies the same reading list to Analyze, Compare Models and Formula Loop. Reports and Markdown recompute suggestions from the current problem, including when opening an older session.

The nine English summaries in references.py point to [Challenge.lean at a fixed revision](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean) ([upstream license](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/LICENSE)). They describe proposition definitions and a structure. A separate source index links theorem names to declaration lines. Matching does not check dependencies, establish proofs or verify claims in a model answer. No upstream checkout or network access is needed for Find Sources.

## Find Counterexample

This offline tool works without an API key. Enter `n^2 <= 2*n`, choose 1 through 100, and select all integers. The first failure is n=3, where the sides are 9 and 6. Choose primes only to restrict the domain. This filter does not identify primes of good reduction.

- One comparison in n using =, ==, !=, <, <=, > or >=. Use integer literals up to 1000000, +, -, *, /, parentheses and non-nested integer powers 1 through 12. Write 1/10 for a tenth.
- The search uses exact fractions and scans up to 5000 consecutive integers within 1 through 1000000. Division by zero is reported separately. No witness in a finite range gives no general proof.
- Run Analyze first if you want a combined report. Find Counterexample replaces the previous check. Generate Result shows the combined report. Export MD also works for a standalone check. Sessions store the input and rerun the local calculation on load. Starting a new analysis clears the check.

## Critique

After Analyze, select a different model or provider and click Critique. Confirm only if you want the selected service to receive the report, including the problem, formulas, interpretation, local check and source suggestions. A review may incur costs and can be incorrect. Distinct model names cannot guarantee independent underlying models. The latest critique is saved with the session and Markdown report. Changing the analysis, interpretation or check clears it.

## Automatic Lean 4 + Mathlib setup

Install Git and make several GB of disk space available. In the desktop app click **Setup Lean** and confirm the download, or use the same installer from the project folder:

```sh
python lean_setup.py
```

The first run uses the network and may take several minutes. If the primary cache fails, setup tries the alternate Mathlib cache and builds missing modules locally, which may take substantially longer. It checks the official Elan 4.5.0 archive against a pinned SHA-256 digest, installs Lean 4.24.0, fetches Mathlib at revision f897ebcf72cd16f89ab4577d0c826cd14afaafc7 and requests the compiled cache for Mathlib.Tactic.NormNum, Mathlib.Tactic.Ring.Basic, Mathlib.Tactic.FieldSimp, Mathlib.Tactic.Linarith and their dependencies. Lake runs upstream build code. Use a trusted network and machine. Supported installer archives cover x86-64 Windows, Linux and macOS, plus ARM64 Linux and macOS.

The managed environment lives in `~/.langlands-solver/lean-4.24.0`. It does not change the shell PATH or global default toolchain. Re-run after an interruption. Completed installations are checked again with a small example. If a previously working installation fails its check, re-run setup to repair it.

After setup, **Lean 4** checks the supplied claim over integers or rationals. Without managed setup the system Lean fallback accepts only small natural sums or products with spaces, e.g. `2 * 3 = 6`. Neither path processes arbitrary model code or validates the entire analysis.

**Türkçe:** Git kuruluysa **Setup Lean** düğmesiyle kurulumu başlatın. Kurulum tamamlanınca **Lean 4** düğmesiyle `2 * 3 = 6` eşitliğini deneyin. Önceki sürümden geçiyorsanız sayı teorisi modülleri için **Setup Lean** düğmesine tekrar basın.

### Integer and rational comparisons and polynomial identities

Run **Setup Lean** once more when upgrading from any release without the number theory modules. This reuses the managed project. Select **Lean 4** and try:

| Input | Scope | Expected outcome |
| --- | --- | --- |
| `0.1+0.2=0.3` | Exact decimal arithmetic | Checked by norm_num |
| `x/3+x/6=0.5*x` | All rational x | Checked by ring1 |
| `1/2=0` | Rational division | Proof fails |
| `n/n=1` | Missing nonzero hypothesis | Unsupported |
| `n != 0 => n/n=1` | All nonzero rational n | Verified under assumptions |
| `n != 0 => n/n=2` | All nonzero rational n | Proof fails |
| `2-5 < -1` | Integer comparison | Checked by norm_num |
| `3^2+1 >= 10` | Integer comparison | Checked by norm_num |
| `(x+y)^2=x^2+2*x*y+y^2` | All integer x and y | Checked by ring1 |
| `(x+y)^2=x^2+y^2` | All integer x and y | Proof fails |

Use +, -, explicit multiplication (*), parentheses and non-nested powers 1–8. Numeric comparisons accept =, ==, !=, <, <=, >, >=. Variables n, x and y are universally quantified in equalities and inequalities. The translator rejects functions, raw Lean code and oversized inputs.

**Domain selection.** A decimal point or division anywhere in a claim selects Lean `Rat` for the entire statement, including all variables. Otherwise it uses `Int`. The generated theorem and successful check report show the domain. Decimal digits are converted directly to exact fractions. Use up to 12 fractional digits and a literal magnitude at most 10^10. Write a leading zero for fractions such as `0.5`.

Division accepts nonzero numeric literals such as `x/(-2)` or individual variables with explicit nonzero conditions. Computed denominators such as `x/(n+1)` and `1/(2-2)` are excluded. Neither floor division nor rounded decimal approximation is inferred. These rules apply to Lean claims. Find Counterexample has its own finite integer domain and syntax.

Generate Result and Export MD include the most recent check. Managed checks show the generated theorem, Mathlib revision and Lean axiom output. A failed proof or timeout leaves the claim unverified. Sessions save the input only. After loading, click Lean 4 to recheck. Starting a new analysis clears the claim.

### Inequalities and sign assumptions

Enter a comparison in **Lean 4** or a model step's `claim` field. The generated proof first tries `linarith`, then `nlinarith` for nonlinear expressions. Both tactics can fail on true statements.

| Input | Expected outcome |
| --- | --- |
| `x >= 0, y > 0 => x+y > 0` | Verified under assumptions |
| `x > 0, y > 0 => x*y > 0` | Verified under assumptions |
| `x^2 >= 0` | Verified for all integers |
| `x^2 > 0` | Proof fails, since x can be zero |
| `n > 0 => 1/n > 0` | Verified for positive rationals |
| `n >= 0 => 1/n > 0` | Unsupported because zero is allowed |

Use at most one sign condition per variable, comparing n, x or y with zero using >, >=, < or <=. Unicode ≥, ≤ and ⇒ work too. A variable used as a divisor in an inequality needs an explicit positive sign condition. Numeric division or decimal notation selects rationals for every variable. Conditions are never inferred from surrounding prose.

### Explicit nonzero hypotheses

In **Lean 4** or a step's `claim` field, enter `n != 0 => n/n = 1`. The generated theorem binds n as a rational number and includes the hypothesis `hn : n ≠ 0`. For two denominators use `x != 0, y != 0 => x/y*y/x = 1`. The Unicode form `n ≠ 0 ⇒ n/n = 1` also works.

For identities with variable denominators, give each divisor variable one condition using !=, > or < against zero. The parser rejects duplicate conditions and conditions on variables absent from the statement. The verifier checks the implication. It cannot establish whether the original problem justifies the assumptions. Check them against the problem before relying on a conditional result.

### Automatic checks for model steps

Run **Setup Lean**, then **Analyze**. Each step may include a separate `claim` string. The app checks supported claims locally after parsing the model response. For example, try this in **Edit Steps**, save and click **Verify Steps**:

```json
{
  "steps": [
    {"title":"Expand","content":"Compare coefficients.","status":"unverified","formula":"","claim":"(x+y)^2=x^2+2*x*y+y^2"},
    {"title":"Check a proposed simplification","content":"Test whether the cross term can be dropped.","status":"unverified","formula":"","claim":"(x+y)^2=x^2+y^2"}
  ],
  "conclusion":"Compare the two local results."
}
```

The expected results are **Verified** and **Proof failed**. Each check applies only to its displayed statement and domain. A failed tactic does not establish falsity. The app leaves the model's own status unchanged. Check that the expression actually represents the argument and its hypotheses.

- The verifier accepts the restricted syntax above. It never runs model-supplied Lean code. When the claim is empty, it can use a comparison in the formula field. Free text is excluded.
- Identical claims run once per batch. The limits are 30 seconds per check and 90 seconds per batch. Reports distinguish unsupported syntax, missing setup, timeout, skipped claims and failed checks.
- Export MD includes local evidence. Loading a session or editing steps discards prior local step results. Use Verify Steps to check again. No provider request is made by that button.

### Natural-number claims

Re-run Setup Lean to fetch Mathlib.Tactic.NormNum.Prime and ModEq. Try these templates in Lean 4 or a JSON claim. The model cannot supply proof code. Arguments are natural literals from 0 to 9999, except for the indicated universal template. Divisors and moduli must be positive.

| Input | Meaning |
| --- | --- |
| `prime(97)` | 97 is prime |
| `divides(3,12)` | 3 divides 12 |
| `divides(3,12*n)` | 3 divides 12n for every natural n |
| `congruent(17,2,5)` | 17 and 2 agree modulo 5 |
| `remainder(17,5,2)` | 17 divided by 5 has remainder 2 |

Each successful managed check contains the Lean input, toolchain, pinned Mathlib revision, assumptions and axiom listing. Re-run the generated file inside the managed project with `lake env lean Claim.lean` using its private Elan environment. Proof checks use a separate process with time and heartbeat limits. This is not a general sandbox for arbitrary Lean programs.

## Source provenance and evaluation

Find Sources uses nine curated entries and 327 column-zero theorem declarations in the pinned Challenge.lean. All 327 scanned declaration blocks contain `sorry`. This describes that file only. A placeholder is not a checked proof, and a source match cannot establish the status of other files. The index stores line numbers, identifiers and placeholder flags. To reproduce it, run `python snapshot.py /path/to/gln` on a checkout containing the pinned commit. It does not execute upstream code.

For an already built, trusted Lean project, the following exports JSON lines with the module, location, declaration kind, pretty-printed type, direct dependencies, transitive axioms and Lean version:

```sh
python index_export.py /path/to/project Mathlib.Tactic.NormNum.Prime Nat.Prime Nat.prime_two
```

The exporter uses the project's Lake environment and imports the chosen module. Run only on trusted local projects. The included fixture distinguishes a primitive axiom, a theorem depending on it, a proof by reflexivity and a definition. The gln revision specifies Lean 4.34.1. The managed verifier uses 4.24.0. No compiled gln results are claimed.

### Benchmarks

Run `python benchmark.py` for local retrieval checks or `python benchmark.py --lean` to include six true and six false statements. The query and formula columns are independent regression cases. `python benchmark.py --replies replies.json` accepts a JSON array of raw response strings in case order and counts valid schemas, exact claim coverage and false claims explicitly labeled proven, proved or verified. It does not infer assertions in prose. These are curated regression tests, not a score for a hosted model.

## Desktop exploration

**Typeset Formula** translates supported SymPy arithmetic to LaTeX and previews it with Matplotlib MathText. Try `2*n^((k-1)/2)`. No external TeX process is used.

**L-functions** plots the magnitude of the uncompleted Riemann zeta or Dirichlet beta function at s = 1/2 + it. Beta uses the primitive character modulo 4 with values [0, 1, 0, -1]. Choose a range from 0 to 100 and 15–50 working decimal digits, then use Plot or the zoom toolbar. The app computes 161 samples with mpmath zeta or dirichlet and converts the results to floats for plotting. The graph is illustrative. Sampled minima do not certify zeros or their multiplicity.

![Critical line view](docs/critical-line.png)
![Source lookup in the desktop app](docs/sources.png)

Cancel discards pending results and stops scheduling subsequent Lean checks in a batch. A running service request or installation can finish in the worker before the next job starts. It may still incur costs. Sage runs have a 60-second timeout and 64 KiB output cap.

### Reproduce the release checks

- Linux desktop or Xvfb with Python 3.12, Tk, SymPy 1.14, Matplotlib 3.10 and mpmath 1.3. Run `xvfb-run -a -s "-screen 0 1440x1000x24" python desktop_check.py` in a clean working directory containing the scripts. It writes two PNGs.
- Run `python live_checks.py LMFDB` to check 11.a1. For providers, run e.g. `python live_checks.py Ollama --model <installed-model>`. OpenAI and Anthropic use OPENAI_API_KEY and ANTHROPIC_API_KEY. Custom API requires --endpoint and optionally SOLVER_CUSTOM_API_KEY. Each provider run sends one fixed prompt and may incur charges. No credentials are stored by the script.
- The offline tests use simulated provider responses and timeouts. Passing them does not establish access to any hosted model.

### External review

`python audit_gln.py /path/to/gln <built-module> <qualified-name> [...]` checks the source revision, toolchain and clean Git status before querying a **trusted, already built** project. It rejects mismatched Lean versions and names. The JSON lines describe the loaded environment. A clean source checkout does not authenticate compiled artifacts or independently replay proofs. No upstream gln build has been validated here.

To evaluate independent judgments, run `python benchmark.py --labels labels.json`. Use a JSON array of objects like `{"query":"Maass forms","lines":[4274]}`. Each list contains acceptable source lines from the curated definition index. An empty list means the reviewer expects abstention. The evaluator reports top-1 precision among returned answers, abstentions on negatives and overall accuracy. Keep the reviewer and data provenance alongside each run.

### Local model regression run

The Ollama adapter requests a JSON schema for Analyze and Compare Models. Test Connection, Critique and Formula Loop still use free text. Model outputs may be incomplete, inaccurate or unrelated even with a valid schema. The desktop checks every parsed step independently.

For a local Ollama instance supporting structured responses, use:

```sh
python collect_replies.py --model smollm2:135m --output replies.json
python benchmark.py --replies replies.json
```

The collector sends twelve short benchmark prompts to the selected local endpoint. It requests exactly one step per example, limits generation to 256 tokens, writes the raw response array incrementally and refuses to replace an existing file. Its prompt and schema ask for unverified labels, so a zero count of false proof labels is not evidence of reasoning accuracy. Check schema validity, exact claim retention and the actual content separately. No personal session data is included.

### Observed local run

Ollama 0.40.26 with SmolLM2 135M F16 (digest prefix 9077fe9d2ae1), Linux CPU, 1024-token context. The same twelve benchmark prompts were used once per configuration. Settings differed in more than one respect, so the difference cannot be attributed to a single parameter.

| Configuration | Valid reports | Exact claim retained in parseable JSON |
| --- | ---: | ---: |
| Initial free-text generation | 0/12 | 1/12 |
| Single-step schema, temperature 0.2, 256-token output cap | 12/12 | 12/12 |

Some structurally valid answers copied example text or made mathematical errors. The model described 91 as prime. The Lean test fails to establish `prime(91)`, and 7 × 13 gives an explicit counterexample. No accuracy claim follows from structural validity. The desktop allows multiple steps, so these single-step rates do not predict its general performance.

### Results statement lookup

Enter `Where is GeneralLinearForms.Main.Laplace used?` in **Find Sources**. Exact qualified names are matched to textual occurrences in the 29 declarations in the Results namespace. Each match links to a source range and lists lines containing quantifiers or arrows. These are navigation hints. Not every arrow is a mathematical hypothesis. Names that Lean resolves through abbreviations, projections or inference may be absent from the text.

Rebuild with `python clause_index.py /path/to/Challenge.lean`. The script checks the pinned source digest before replacing the index. The independent [apolloh0 clause table](https://github.com/apolloh0/gln-statement-check/blob/99812220a9c3d614ef35dca7ef51dac3308aa38c/gln-headline-clauses-by-dependency-size.csv) was used only for evaluation. Its Challenge.lean has the same Git blob as the pinned gln copy. Download the raw CSV with original line endings and run `python evaluate_clauses.py /path/to/table.csv`.

For the source-only baseline on 259 externally supplied qualified names, 256 returned the exact expected theorem set. Three had no match. Precision among returned top results was 256/256 and overall exact-set agreement was 256/259 (98.84%). The external labels are mechanical source associations. This benchmark does not establish expert relevance for natural-language questions or mathematical correctness.

When no explicit match exists, lookup checks the direct constants in the exported Lean types. The fallback recovered all three missing first results and gave 258/259 exact sets. One extra hit for `LocalLanglandsTheory.Datum.IsLanglands` came from the elaborated type of `Results.grandRiemann`. These results measure the same data used during development, not performance on unseen human questions.

### External verification records

[Andrew Sutherland's MIT record](https://math.mit.edu/~drew/gln/) dated 2026-12-30 15:40 UTC lists six passed checks and two without a verdict. The comparator used a changed allocator setting. [The comparison to the pinned revision](https://github.com/constantterm/gln/compare/2e2c0bfdd88ec0fd0bc137d3b503558aeb2d7474...9924a353b78b2920c20fdf585ae0e302d6206451) shows only README.md changed. These checks address formal statements. Whether the statements express the intended mathematics remains a separate question.

To inspect the [challenge export](https://math.mit.edu/~drew/gln/exports/Results-challenge.ndjson.zst) as data, install zstd and run `python inspect_challenge.py /path/to/Results-challenge.ndjson.zst`. The tool checks the published SHA-256 digests of both compressed and uncompressed data and traverses the type and body expressions separately. It reports direct constants and direct occurrences of sorryAx in each selected statement body. It does not load upstream Lean code, follow transitive proof dependencies or replay the separate solution export.

The included `challenge_metadata.json` was generated with the preceding inspector from 19,009,484 expression records. All 29 requested declarations were found with direct sorryAx references in their challenge bodies. The public MIT index matched all 29 names and source lines. Its solution export is a separate artifact. These placeholder flags describe the comparison targets, not the proof implementations.
