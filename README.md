# Langlands Solver Pro

Explore mathematical questions with Langlands-inspired prompts, local arithmetic and external data. Inspired by [constantterm/gln](https://github.com/constantterm/gln). The application does not import its Lean proofs. Prompts guide the model and cannot guarantee that it follows the framework.

**Educational software.** All generated claims and status labels are unverified. Numerical examples cannot prove a conjecture.

## Quick start

Use Python 3.10+ with Tk and a desktop display. On Debian or Ubuntu install python3-tk if missing.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python langlands_solver.py
```

On Windows activate with `.venv\Scripts\activate`. Choose OpenAI or Anthropic and enter an available model ID and key, or start Ollama with a locally installed model. Custom API sends JSON with prompt and model and expects a response or text field. Test Connection makes a real request.

## Try an example

1. Choose Edit Problem and enter “For a weight 2 normalized holomorphic cuspidal newform of trivial character, explain the good prime bound at p=7. Use n for p.”
2. Analyze requests JSON steps with explanations, formulas, claim labels and a conclusion. Malformed responses remain visible as raw text. View History shows recent excerpts.
3. Set Parameters to n=7, k=2 and ε=0.01. Try Process Formula with `2*n^((k-1)/2)`. The expected bound is approximately 5.2915. The plot illustrates the formula and does not check whether a prime divides the level.
4. Auto Process evaluates locally. Formula Loop sends the examples and problem to the selected model for interpretation. Edit Steps accepts the same JSON format as Analyze. Export MD includes the conclusion and latest loop.
5. Try LMFDB Query with `11.a1`. Suggestions use up to three candidate conductors extracted from the problem. Compare Models sends the problem to two configurations.

Arithmetic supports n, k, epsilon or ε, decimal numbers, parentheses and + - * / ^. Complexity and exponent limits apply. Functions, nested powers, assignments and general LaTeX are unsupported.

## Optional local tools and privacy

- Lean 4 on PATH checks a single small natural-number sum or product such as `2 * 3 = 6` using a generated example and decide. This check says nothing about the rest of the report.
- SageMath on PATH executes local code with your account privileges. Run only trusted code.
- Use trusted endpoints and HTTPS for remote services. Model requests may incur charges. LMFDB receives labels or candidate conductors. Sessions store plaintext problems, history and reports. The API key field is excluded. Treat exported Markdown as untrusted text.
- Run `python -m unittest -v` for offline checks. The local Lean integration test skips when Lean is absent.

## Türkçe

Langlands kavramlarıyla matematiksel keşif için deneysel masaüstü aracı. Model yanıtları ve varsayım etiketleri doğrulanmamıştır. Lean yalnızca girilen basit aritmetik eşitliği denetler.

[Development roadmap](ROADMAP.md) · MIT License

## Offline source lookup

Use Edit Problem, enter “How do Frobenius and Hecke data match?” and click Find Sources. The local keyword index ranks up to three related definitions. It supplies the same reading list to Analyze, Compare Models and Formula Loop. Reports and Markdown recompute suggestions from the current problem, including when opening an older session.

The six English summaries in references.py point to [Challenge.lean at a fixed revision](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean) ([upstream license](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/LICENSE)). They describe proposition definitions only. Matching does not check dependencies, establish proofs or verify claims in a model answer. No upstream checkout or network access is needed for Find Sources.

## Find Counterexample

This offline tool works without an API key. Enter `n^2 <= 2*n`, choose 1 through 100, and select all integers. The first failure is n=3, where the sides are 9 and 6. Choose primes only to restrict the domain. This filter does not identify primes of good reduction.

- One comparison in n using =, ==, !=, <, <=, > or >=. Use integer literals up to 1000000, +, -, *, /, parentheses and non-nested integer powers 1 through 12. Write 1/10 for a tenth.
- The search uses exact fractions and scans up to 5000 consecutive integers within 1 through 1000000. Division by zero is reported separately. No witness in a finite range gives no general proof.
- Run Analyze first if you want a combined report. Find Counterexample replaces the previous check. Generate Result shows the combined report. Export MD also works for a standalone check. Sessions store the input and rerun the local calculation on load. Starting a new analysis clears the check.

## Critique

After Analyze, select a different model or provider and click Critique. Confirm only if you want the selected service to receive the report, including the problem, formulas, interpretation, local check and source suggestions. A review may incur costs and can be incorrect. Distinct model names cannot guarantee independent underlying models. The latest critique is saved with the session and Markdown report. Changing the analysis, interpretation or check clears it.
