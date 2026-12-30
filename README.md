# Langlands Solver Pro

Desktop GUI that forces any LLM to reason inside a fixed Langlands-inspired framework, with added symbolic computation, visualization, and session management.

Inspired by the anonymous Lean repository [constantterm/gln](https://github.com/constantterm/gln). Independent checks by Andrew Sutherland (MIT).

---

## Features

- Pluggable LLMs (OpenAI, Anthropic, Ollama, Custom API)
- Fixed Langlands logic framework enforced in every prompt
- **Auto Process Formulas**: Takes formulas from model steps and runs them through SymPy
- Manual SymPy formula processing
- **Ramanujan bound visualization** (matplotlib)
- Save / Load session (JSON)
- Written result generation
- References to full tools: SageMath, LMFDB, PARI/GP

---

## Requirements

```bash
pip install sympy matplotlib
```

Python 3.8+ and tkinter (usually included).

---

## Usage

```bash
python langlands_solver.py
```

1. Set provider + model + API key
2. Test Connection
3. Edit Problem
4. Analyze
5. Auto Process Formulas or Visualize Bound
6. Save Session if desired

---

## English

This is an experimental educational tool. It does not prove or verify the Langlands program. It uses the high-level ideas as a constrained reasoning scaffold for LLMs and adds light symbolic/numeric support with SymPy + visualization.

For real computations use:
- SageMath
- LMFDB
- PARI/GP

---

## Türkçe

Deneysel bir eğitim aracıdır. Langlands programını kanıtlamaz. LLM’leri sabit bir çerçeve içinde düşünmeye zorlar ve SymPy ile basit formül işleme + görselleştirme ekler.

Gerçek hesaplamalar için SageMath veya LMFDB kullanın.

---

## References

- constantterm/gln
- Andrew Sutherland (MIT)
- SageMath, LMFDB

MIT License
