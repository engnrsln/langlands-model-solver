# Langlands Solver Pro

Desktop GUI that forces any LLM to reason inside a fixed Langlands-inspired framework, with symbolic computation, visualization, session management, and LMFDB queries.

Inspired by the anonymous Lean repository [constantterm/gln](https://github.com/constantterm/gln). Independent checks by Andrew Sutherland (MIT).

---

## Features

- Pluggable LLMs (OpenAI, Anthropic, Ollama, Custom API)
- Fixed Langlands logic framework enforced in every prompt
- Auto Process Formulas (SymPy)
- Manual SymPy formula processing
- Ramanujan bound visualization (matplotlib)
- **LMFDB Query**: Fetch elliptic curve data (conductor, rank, etc.) from the L-functions and Modular Forms Database
- Save / Load session (JSON)
- Written result generation

---

## Requirements

```bash
pip install sympy matplotlib
```

---

## Usage

```bash
python langlands_solver.py
```

Use the **LMFDB Query** button with labels like `11a1`, `37a1`, `389a1`.

---

## English

Experimental educational tool. It does not prove the Langlands program. It constrains LLM reasoning and adds light computation + LMFDB access.

For full calculations use SageMath.

---

## Türkçe

Deneysel eğitim aracı. LLM’leri Langlands çerçevesinde düşünmeye zorlar, SymPy + görselleştirme + LMFDB sorgusu ekler.

Gerçek hesaplamalar için SageMath kullanın.

---

## References

- constantterm/gln
- Andrew Sutherland (MIT)
- LMFDB: https://www.lmfdb.org/
- SageMath

MIT License
