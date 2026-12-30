# Langlands Solver Pro

Desktop GUI that forces any LLM to reason inside a fixed Langlands-inspired framework, with symbolic computation, visualization, session management, LMFDB queries, model comparison, SageMath support, formula loop, dark mode, step editor, and history viewer.

Inspired by [constantterm/gln](https://github.com/constantterm/gln). Independent checks by Andrew Sutherland (MIT).

---

## Features

- Pluggable LLMs (OpenAI, Anthropic, Ollama, Custom API)
- Fixed Langlands logic framework enforced in every prompt
- **Formula Loop**: Model generates formulas → SymPy calculates them → model reinterprets the numerical results
- **Dark Mode** toggle
- **Edit Steps**: Directly edit generated steps and formulas
- **View History**: Browse previous analyses
- Compare Models
- Auto / manual SymPy formula processing
- Ramanujan bound visualization
- Improved LMFDB query (by label or rank=1 examples)
- Sage Templates + custom Sage runner
- Save / Load session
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
3. **Edit Steps** if you want to tweak the output
4. **Dark Mode** for comfort
5. **View History** to revisit past runs

---

## English / Türkçe

Experimental educational tool. Constrains LLM reasoning to a Langlands-inspired framework and adds practical computation + UX tools.

Deneysel eğitim aracı. LLM’leri sabit Langlands çerçevesinde tutar, formül döngüsü, dark mode, adım düzenleme ve geçmiş görüntüleyici ekler.

---

## References

- constantterm/gln
- Andrew Sutherland (MIT)
- LMFDB
- SageMath

MIT License
