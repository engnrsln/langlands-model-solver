# Langlands Solver Pro

Desktop GUI that forces any LLM to reason inside a fixed Langlands-inspired framework, with symbolic computation, visualization, session management, LMFDB queries, model comparison, and basic SageMath support.

Inspired by [constantterm/gln](https://github.com/constantterm/gln). Independent checks by Andrew Sutherland (MIT).

---

## Features

- Pluggable LLMs (OpenAI, Anthropic, Ollama, Custom API)
- Fixed Langlands logic framework
- **Compare Models**: Run the same problem on two different models
- Auto / manual SymPy formula processing
- Ramanujan bound visualization
- LMFDB elliptic curve query
- **Run Sage**: Execute simple SageMath commands (requires `sage` in PATH)
- Save / Load session
- Written result generation

---

## Requirements

```bash
pip install sympy matplotlib
```

Optional: SageMath installed and available as `sage` in your terminal.

---

## Usage

```bash
python langlands_solver.py
```

- **Compare Models**: After writing a problem, click it and enter a second model name.
- **Run Sage**: Enter code like `EllipticCurve('11a1').rank()`.

---

## English / Türkçe

Experimental educational tool. Constrains LLM reasoning to a Langlands-inspired framework and adds light computation tools.

Deneysel eğitim aracı. LLM’leri sabit Langlands çerçevesinde tutar ve temel hesaplama araçları ekler.

---

## References

- constantterm/gln
- Andrew Sutherland (MIT)
- LMFDB
- SageMath

MIT License
