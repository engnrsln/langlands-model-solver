# Langlands Solver Pro

Desktop GUI that forces any LLM to reason inside a fixed Langlands-inspired framework, with symbolic computation, visualization, session management, LMFDB queries, model comparison, SageMath support, formula loop, dark mode, step editor, history viewer, auto LMFDB suggestions, and Markdown export.

Inspired by [constantterm/gln](https://github.com/constantterm/gln). Independent checks by Andrew Sutherland (MIT).

---

## Features

- Pluggable LLMs (OpenAI, Anthropic, Ollama, Custom API)
- Fixed Langlands logic framework enforced in every prompt
- **Formula Loop**: Model generates formulas → SymPy calculates them → model reinterprets the numerical results
- **Suggest LMFDB**: Automatically scans the problem for potential conductors and suggests related elliptic curves
- **Export MD**: Save the analysis as a clean Markdown file
- **Dark Mode** toggle
- **Edit Steps**: Directly edit generated steps and formulas
- **View History**: Browse previous analyses
- Compare Models
- Improved SymPy formula parsing (handles more notation)
- Ramanujan bound visualization
- LMFDB query (by label or rank=1 examples)
- Sage Templates + custom Sage runner
- Save / Load session
- Status bar for feedback
- Written result generation

---

## Requirements

```bash
pip install sympy matplotlib
```

Optional: SageMath in PATH.

---

## Usage

```bash
python langlands_solver.py
```

1. Write a problem → **Analyze**
2. **Formula Loop** for calculation + reinterpretation
3. **Suggest LMFDB** to find related elliptic curves from the problem text
4. **Export MD** to save a nice report
5. **Edit Steps** / **Dark Mode** / **View History** as needed

---

## English / Türkçe

Experimental educational tool. Constrains LLM reasoning to a Langlands-inspired framework and closes the loop between language, formulas, and real data (LMFDB + SymPy + optional Sage).

Deneysel eğitim aracı. LLM’leri sabit Langlands çerçevesinde tutar; formül döngüsü, otomatik LMFDB önerisi ve Markdown export ekler.

---

## References

- constantterm/gln
- Andrew Sutherland (MIT)
- LMFDB
- SageMath

MIT License
