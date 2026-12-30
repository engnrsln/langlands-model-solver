# Langlands Solver Pro

Desktop GUI that forces any LLM to reason inside a fixed Langlands-inspired framework, with symbolic computation, visualization, session management, LMFDB queries, model comparison, SageMath support, and a **formula → calculation → reinterpretation loop**.

Inspired by [constantterm/gln](https://github.com/constantterm/gln). Independent checks by Andrew Sutherland (MIT).

---

## Features

- Pluggable LLMs (OpenAI, Anthropic, Ollama, Custom API)
- Fixed Langlands logic framework enforced in every prompt
- **Formula Loop**: Model generates formulas → SymPy calculates them → model reinterprets the numerical results in Langlands context
- Compare Models (same problem on two models)
- Auto / manual SymPy formula processing
- Ramanujan bound visualization
- LMFDB elliptic curve query
- **Sage Templates**: One-click common computations (rank, a_n, dimensions, etc.)
- Run custom Sage code
- Save / Load session
- Written result generation

---

## Requirements

```bash
pip install sympy matplotlib
```

Optional: SageMath installed and available as `sage` in your PATH.

---

## Usage

```bash
python langlands_solver.py
```

1. Write a problem and click **Analyze**.
2. Click **Formula Loop** to calculate the formulas and let the model reinterpret the numbers.
3. Use **Sage Templates** for quick elliptic curve / modular form calculations.
4. **Compare Models** to see differences between LLMs.

---

## English / Türkçe

Experimental educational tool. Constrains LLM reasoning to a Langlands-inspired framework and closes the loop between symbolic formulas and numerical results.

Deneysel eğitim aracı. LLM’leri sabit Langlands çerçevesinde tutar ve formül → hesap → yeniden yorumlama döngüsü ekler.

---

## References

- constantterm/gln
- Andrew Sutherland (MIT)
- LMFDB
- SageMath

MIT License
