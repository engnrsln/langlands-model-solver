# Langlands Model Solver

A desktop GUI application that lets you analyze problems using a **fixed Langlands program framework**, while plugging in any external large language model (OpenAI, Anthropic, Ollama, or a custom API).

The core mathematical logic is derived from the anonymous Lean formalization repository **[constantterm/gln](https://github.com/constantterm/gln)** (December 2026), which claims proofs of Langlands reciprocity for GLₙ, the grand Riemann hypothesis, Ramanujan–Selberg bounds, and related results. Independent verification is being carried out by **Andrew Sutherland (MIT)**.

**New:** Basic symbolic formula processing with SymPy + references to full computational tools (SageMath, LMFDB).

---

## What this repository does

- Provides a simple Tkinter GUI where you can write any problem.
- Lets you choose and connect an external LLM (OpenAI, Claude, local Ollama, or custom endpoint).
- Forces the model to reason **only** inside a fixed Langlands-inspired framework:
  - Galois ↔ Automorphic correspondence
  - Grand Riemann hypothesis (critical line)
  - Ramanujan / Selberg growth bounds
  - Automorphy of motives
- Displays step-by-step analysis with formulas.
- Generates a written narrative result based on the model’s output.
- **Processes basic formulas symbolically** with SymPy (simplify, numerical evaluation).
- Points to external tools for real Langlands computations.

This is an experimental educational / exploratory tool. It does **not** verify the correctness of the original Lean proofs; it only uses the high-level ideas as a constrained reasoning scaffold for an LLM.

---

## Computational Capabilities

### Built-in (SymPy)
- Parse and simplify formulas (e.g. Ramanujan-type bounds).
- Numerical evaluation with example values.
- Button: **Process Formula (SymPy)**

### External Tools for Full Langlands Calculations
| Tool | What it can do | Link |
|------|----------------|------|
| **SageMath** | Modular forms, L-functions, elliptic curves, Galois representations, modular method | https://www.sagemath.org/ |
| **LMFDB** | Database of millions of L-functions, modular forms, elliptic curves | https://www.lmfdb.org/ |
| **PARI/GP** | Fast number-theoretic computations (used inside Sage) | https://pari.math.u-bordeaux.fr/ |
| **Magma** | Advanced computational algebraic number theory | https://magma.maths.usyd.edu.au/ |

For serious work, use SageMath. This GUI is a reasoning + light computation layer on top of LLMs.

---

## English Explanation

This tool was built after examining the massive anonymous Lean library `constantterm/gln`. The library claims to formalize major parts of the Langlands program. While full verification is still ongoing (Andrew Sutherland at MIT has been checking the proofs), the high-level statements (reciprocity, grand Riemann, Ramanujan bounds, etc.) provide a rich conceptual framework.

The GUI allows a user to:
1. Select any LLM backend.
2. Pose an arbitrary problem (mathematical or analogical).
3. Have the model analyze it **strictly** inside the Langlands-derived logic.
4. Receive a clear, step-by-step written explanation with formulas.
5. Process simple formulas with SymPy.
6. Be guided toward proper computational libraries (SageMath etc.) for real calculations.

It is intentionally model-agnostic so you can experiment with different LLMs while keeping the mathematical constraints fixed.

---

## Türkçe Açıklama

Bu araç, anonim Lean formalizasyon deposu **constantterm/gln** incelendikten sonra oluşturulmuştur. Depo, Langlands programının önemli kısımlarını (GLₙ reciprocity, grand Riemann hipotezi, Ramanujan–Selberg sınırları vb.) kanıtladığını iddia etmektedir. MIT’den Andrew Sutherland bağımsız doğrulama çalışmalarını sürdürmektedir.

GUI şunları yapmanıza olanak tanır:
1. Herhangi bir LLM (OpenAI, Claude, Ollama veya özel API) seçmek.
2. İstediğiniz bir problemi yazmak.
3. Modelin analizi **yalnızca** Langlands çerçevesi içinde yapmasını sağlamak.
4. Formüllerle birlikte adım adım yazılı bir sonuç almak.
5. Basit formülleri SymPy ile işlemek.
6. Gerçek hesaplamalar için SageMath, LMFDB gibi araçlara yönlendirilmek.

Bu bir eğitimsel / deneysel araçtır. Orijinal Lean kanıtlarının doğruluğunu iddia etmez; sadece yüksek seviye fikirleri bir LLM için kısıtlı bir düşünme iskelesi olarak kullanır.

---

## References / Atıflar

- Anonymous Lean repository: [constantterm/gln](https://github.com/constantterm/gln)
- Independent verification efforts: Andrew Sutherland (MIT)
- SageMath: https://www.sagemath.org/
- LMFDB: https://www.lmfdb.org/
- Related discussion and early checks appeared on X/Twitter and mathematical blogs in late December 2026.

---

## Requirements

- Python 3.8+
- `sympy` (for formula processing): `pip install sympy`
- No other external packages required for the GUI itself (uses standard library + tkinter)

## Usage

```bash
pip install sympy
python langlands_solver.py
```

1. Choose a provider (OpenAI, Anthropic, Ollama, or Custom).
2. Enter the model name and API key (if needed).
3. Click “Test Connection”.
4. Write your problem and click “Analyze with Model”.
5. Use “Process Formula (SymPy)” for basic symbolic work.

---

## License

MIT License — free to use, modify, and distribute.
