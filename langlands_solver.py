import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk, simpledialog, filedialog
import json
import urllib.request
import urllib.error
import sympy as sp
from sympy import symbols, simplify, N, parse_expr, sympify
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import subprocess
from datetime import datetime
import re

class LanglandsModelGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Langlands Solver Pro")
        self.root.geometry("1200x900")
        self.dark_mode = False
        self.apply_theme()

        self.core_logic = {
            "galois_to_automorphic": "Geometric Galois representation → Automorphic form",
            "automorphic_to_galois": "Automorphic form → Galois representation",
            "grand_riemann": "L-function zeros lie on the critical line (Re(s)=1/2)",
            "ramanujan_selberg": "Coefficient growth bound |aₙ| ≤ n^{k/2+ε}",
            "motives": "Motives are automorphic + Hasse-Weil L-functions"
        }

        self.selected_model = tk.StringVar(value="OpenAI")
        self.api_key = tk.StringVar()
        self.custom_endpoint = tk.StringVar(value="http://localhost:11434/api/generate")
        self.model_name = tk.StringVar(value="gpt-4o")

        self.problem_text = ""
        self.steps = []
        self.history = []

        self.build_ui()

    def apply_theme(self):
        if self.dark_mode:
            self.bg = "#1e1e1e"
            self.fg = "#e0e0e0"
        else:
            self.bg = "#f7f7f7"
            self.fg = "#000000"
        self.root.configure(bg=self.bg)

    def toggle_dark(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()
        self.text.configure(bg=self.bg, fg=self.fg, insertbackground=self.fg)
        self.status.config(bg=self.bg, fg=self.fg)
        self.set_text(self.text.get("1.0", tk.END))

    def build_ui(self):
        settings = tk.LabelFrame(self.root, text="Model & API Settings", bg=self.bg, fg=self.fg, font=("Arial", 10, "bold"))
        settings.pack(fill=tk.X, padx=12, pady=6)

        tk.Label(settings, text="Provider:", bg=self.bg, fg=self.fg).grid(row=0, column=0, padx=6, pady=4, sticky="w")
        provider = ttk.Combobox(settings, textvariable=self.selected_model,
                                values=["OpenAI", "Anthropic", "Ollama", "Custom API"], state="readonly", width=16)
        provider.grid(row=0, column=1, padx=6, pady=4)
        provider.bind("<<ComboboxSelected>>", lambda e: self.update_model_hint())

        tk.Label(settings, text="Model:", bg=self.bg, fg=self.fg).grid(row=0, column=2, padx=6, pady=4, sticky="w")
        tk.Entry(settings, textvariable=self.model_name, width=20).grid(row=0, column=3, padx=6, pady=4)

        tk.Label(settings, text="API Key:", bg=self.bg, fg=self.fg).grid(row=1, column=0, padx=6, pady=4, sticky="w")
        tk.Entry(settings, textvariable=self.api_key, width=38, show="*").grid(row=1, column=1, columnspan=2, padx=6, pady=4, sticky="w")

        tk.Label(settings, text="Endpoint:", bg=self.bg, fg=self.fg).grid(row=1, column=3, padx=6, pady=4, sticky="w")
        tk.Entry(settings, textvariable=self.custom_endpoint, width=32).grid(row=1, column=4, padx=6, pady=4)

        tk.Button(settings, text="Test Connection", command=self.test_connection, bg="#1976D2", fg="white").grid(row=0, column=4, padx=6, pady=4)
        tk.Button(settings, text="Dark Mode", command=self.toggle_dark, bg="#424242", fg="white").grid(row=0, column=5, padx=6, pady=4)

        btn_frame1 = tk.Frame(self.root, bg=self.bg)
        btn_frame1.pack(fill=tk.X, padx=12, pady=2)
        btn_frame2 = tk.Frame(self.root, bg=self.bg)
        btn_frame2.pack(fill=tk.X, padx=12, pady=2)

        buttons1 = [
            ("Edit Problem", self.edit_problem, "#0288D1"),
            ("Analyze", self.analyze_with_model, "#7B1FA2"),
            ("Formula Loop", self.formula_calculation_loop, "#6A1B9A"),
            ("Compare Models", self.compare_models, "#4A148C"),
            ("Edit Steps", self.edit_steps, "#00897B"),
            ("View History", self.view_history, "#5D4037"),
            ("Export MD", self.export_markdown, "#1565C0"),
        ]
        buttons2 = [
            ("Auto Process", self.auto_process_formulas, "#5E35B1"),
            ("Process Formula", self.process_formula, "#4527A0"),
            ("Visualize Bound", self.visualize_ramanujan, "#00838F"),
            ("LMFDB Query", self.query_lmfdb, "#00695C"),
            ("Suggest LMFDB", self.suggest_lmfdb, "#004D40"),
            ("Sage Templates", self.sage_templates, "#1B5E20"),
            ("Run Sage", self.run_sage, "#2E7D32"),
            ("Save Session", self.save_session, "#388E3C"),
            ("Load Session", self.load_session, "#43A047"),
            ("Generate Result", self.generate_result, "#F57C00"),
            ("Show Logic", self.show_core_logic, "#EF6C00"),
        ]

        for text, cmd, color in buttons1:
            tk.Button(btn_frame1, text=text, command=cmd, bg=color, fg="white", font=("Arial", 8)).pack(side=tk.LEFT, padx=2)
        for text, cmd, color in buttons2:
            tk.Button(btn_frame2, text=text, command=cmd, bg=color, fg="white", font=("Arial", 8)).pack(side=tk.LEFT, padx=2)

        self.text = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, font=("Consolas", 11), bg=self.bg, fg=self.fg)
        self.text.pack(padx=15, pady=8, fill=tk.BOTH, expand=True)

        self.status = tk.Label(self.root, text="Ready", bg=self.bg, fg=self.fg, anchor="w")
        self.status.pack(fill=tk.X, padx=15, pady=2)

        self.set_text("Langlands Solver Pro\n\n"
                      "Fixed Langlands framework always enforced.\n"
                      "New: Auto LMFDB Suggest • Markdown Export • Better Formula Parsing • Status Bar\n\n"
                      "SageMath optional (must be in PATH).")

    def set_status(self, msg):
        self.status.config(text=msg)

    def set_text(self, content):
        self.text.config(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, content)
        self.text.config(state=tk.DISABLED)

    def export_markdown(self):
        if not self.problem_text and not self.steps:
            messagebox.showinfo("Info", "Nothing to export yet.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".md", filetypes=[("Markdown", "*.md")])
        if not path:
            return
        md = f"# Langlands Analysis\n\n**Model:** {self.selected_model.get()} / {self.model_name.get()}\n\n## Problem\n\n{self.problem_text}\n\n## Steps\n\n"
        for s in self.steps:
            md += f"### {s.get('title','')}\n\n{s.get('content','')}\n\n**Formula:** `{s.get('formula','')}`\n\n"
        md += "\n---\nGenerated by Langlands Solver Pro\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(md)
        messagebox.showinfo("Exported", path)
        self.set_status(f"Exported to {os.path.basename(path)}")

    def suggest_lmfdb(self):
        if not self.problem_text:
            messagebox.showinfo("Info", "Write a problem first.")
            return
        # Simple heuristic: look for numbers that could be conductors
        numbers = re.findall(r'\b(\d{2,5})\b', self.problem_text)
        suggestions = []
        for n in set(numbers[:3]):
            try:
                url = f"https://www.lmfdb.org/api/ec_curvedata/?conductor=i{n}&_format=json&_limit=3"
                req = urllib.request.Request(url)
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode())
                if data and isinstance(data, list) and len(data) > 0:
                    for c in data[:2]:
                        suggestions.append(f"{c.get('lmfdb_label','?')} (cond={n}, rank={c.get('rank','?')})")
            except:
                pass
        if suggestions:
            text = "=== SUGGESTED LMFDB CURVES ===\n\n" + "\n".join(suggestions)
            text += "\n\nUse LMFDB Query with these labels for more details."
            self.set_text(text)
            self.set_status(f"Found {len(suggestions)} LMFDB suggestions")
        else:
            self.set_text("No automatic LMFDB suggestions found.\nTry querying rank=1 examples or specific labels like 11a1.")
            self.set_status("No LMFDB suggestions")

    def edit_steps(self):
        if not self.steps:
            messagebox.showinfo("Info", "No steps yet. Run Analyze first.")
            return
        win = tk.Toplevel(self.root)
        win.title("Edit Steps")
        win.geometry("700x500")
        text = scrolledtext.ScrolledText(win, wrap=tk.WORD, font=("Consolas", 10))
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        content = ""
        for i, s in enumerate(self.steps):
            content += f"STEP {i+1}: {s.get('title','')}\nExplanation: {s.get('content','')}\nFormula: {s.get('formula','')}\n\n"
        text.insert("1.0", content)

        def save_steps():
            raw = text.get("1.0", tk.END)
            self.parse_steps(raw)
            messagebox.showinfo("Saved", "Steps updated.")
            win.destroy()
            self.set_status("Steps updated")

        tk.Button(win, text="Save Steps", command=save_steps, bg="#388E3C", fg="white").pack(pady=5)

    def view_history(self):
        if not self.history:
            messagebox.showinfo("Info", "No history yet.")
            return
        win = tk.Toplevel(self.root)
        win.title("History")
        win.geometry("800x600")
        text = scrolledtext.ScrolledText(win, wrap=tk.WORD, font=("Consolas", 10))
        text.pack(fill=tk.BOTH, expand=True)
        for h in reversed(self.history[-20:]):
            text.insert(tk.END, f"=== {h['time']} ===\nProblem: {h['problem'][:200]}...\n\n{h['reply'][:500]}...\n\n")
        text.config(state=tk.DISABLED)

    def update_model_hint(self):
        provider = self.selected_model.get()
        if provider == "OpenAI":
            self.model_name.set("gpt-4o")
        elif provider == "Anthropic":
            self.model_name.set("claude-3-5-sonnet-20241022")
        elif provider == "Ollama":
            self.model_name.set("llama3.1")

    def test_connection(self):
        try:
            self.set_status("Testing connection...")
            reply = self.call_model("Reply with: Connection successful")
            messagebox.showinfo("Success", reply[:200])
            self.set_status("Connection OK")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.set_status("Connection failed")

    def call_model(self, prompt: str) -> str:
        provider = self.selected_model.get()
        key = self.api_key.get().strip()
        model = self.model_name.get().strip()

        if provider == "OpenAI":
            if not key: raise ValueError("API key required")
            url = "https://api.openai.com/v1/chat/completions"
            data = {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.3}
            req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as resp:
                return json.loads(resp.read().decode())["choices"][0]["message"]["content"]

        elif provider == "Anthropic":
            if not key: raise ValueError("API key required")
            url = "https://api.anthropic.com/v1/messages"
            data = {"model": model, "max_tokens": 1500, "messages": [{"role": "user", "content": prompt}]}
            req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"x-api-key": key, "anthropic-version": "2023-06-01", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as resp:
                return json.loads(resp.read().decode())["content"][0]["text"]

        elif provider == "Ollama":
            url = self.custom_endpoint.get().strip()
            data = {"model": model, "prompt": prompt, "stream": False}
            req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=180) as resp:
                return json.loads(resp.read().decode()).get("response", "")

        else:
            url = self.custom_endpoint.get().strip()
            data = {"prompt": prompt, "model": model}
            headers = {"Content-Type": "application/json"}
            if key: headers["Authorization"] = f"Bearer {key}"
            req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers)
            with urllib.request.urlopen(req, timeout=90) as resp:
                result = json.loads(resp.read().decode())
                return result.get("response") or result.get("text") or str(result)

    def formula_calculation_loop(self):
        if not self.steps:
            messagebox.showinfo("Info", "First run Analyze to generate steps with formulas.")
            return
        self.set_status("Processing formulas...")
        results = []
        for i, step in enumerate(self.steps):
            formula = step.get("formula", "").strip()
            if not formula or formula.lower() in ["n/a", "none", "-"]:
                continue
            try:
                processed = self._sympy_process(formula)
                results.append(f"Step {i+1}: {formula}\n→ {processed}")
            except Exception as e:
                results.append(f"Step {i+1}: {formula}\n→ Could not process ({e})")

        if not results:
            messagebox.showinfo("Info", "No processable formulas found in steps.")
            self.set_status("No formulas to process")
            return

        calc_summary = "\n\n".join(results)
        self.set_text("=== FORMULA CALCULATIONS ===\n\n" + calc_summary + "\n\nAsking model to reinterpret...")
        self.root.update()

        reinterpret_prompt = f"""You previously analyzed this problem under the Langlands framework.

Problem: {self.problem_text}

Here are the calculated results of the formulas you proposed:
{calc_summary}

Now reinterpret the results. Explain what these numbers mean in the Langlands context (Ramanujan bounds, critical line, automorphy, etc.).
Keep the same step format if possible.
"""
        try:
            reply = self.call_model(reinterpret_prompt)
            self.set_text("=== FORMULA LOOP RESULT ===\n\n" + calc_summary + "\n\n=== MODEL REINTERPRETATION ===\n\n" + reply)
            self.set_status("Formula loop completed")
        except Exception as e:
            self.set_text("=== FORMULA CALCULATIONS ===\n\n" + calc_summary + f"\n\nReinterpretation failed: {e}")
            self.set_status("Reinterpretation failed")

    def sage_templates(self):
        templates = {
            "11a1 Rank": "EllipticCurve('11a1').rank()",
            "37a1 Conductor & Rank": "E = EllipticCurve('37a1'); print(E.conductor(), E.rank())",
            "First 10 a_n of 11a1": "EllipticCurve('11a1').anlist(10)",
            "Modular form dim Gamma0(11)": "ModularForms(11,2).dimension()",
            "Newforms level 11": "Newforms(11,2)"
        }
        choice = simpledialog.askstring("Sage Templates", "Choose template or type custom:\n" + "\n".join(f"- {k}" for k in templates))
        if not choice:
            return
        code = templates.get(choice, choice)
        self.run_sage_code(code)

    def run_sage_code(self, code):
        self.set_status("Running Sage...")
        try:
            result = subprocess.run(["sage", "-c", code], capture_output=True, text=True, timeout=60)
            output = result.stdout or result.stderr
            self.set_text(f"=== SAGE ===\nCode: {code}\n\n{output}")
            self.set_status("Sage finished")
        except FileNotFoundError:
            messagebox.showerror("Sage", "SageMath not found. Install it and ensure 'sage' is in PATH.")
            self.set_status("Sage not found")
        except Exception as e:
            messagebox.showerror("Sage Error", str(e))
            self.set_status("Sage error")

    def run_sage(self):
        code = simpledialog.askstring("SageMath", "Enter Sage code:", initialvalue="EllipticCurve('11a1').rank()")
        if code:
            self.run_sage_code(code)

    def compare_models(self):
        if not self.problem_text.strip():
            messagebox.showwarning("Warning", "Write a problem first.")
            return
        second = simpledialog.askstring("Compare", "Second model name:")
        if not second:
            return
        original = self.model_name.get()
        try:
            self.set_status("Comparing models...")
            self.set_text("Comparing models...")
            self.root.update()
            self.model_name.set(original)
            reply1 = self.call_model(self._get_prompt())
            self.model_name.set(second)
            reply2 = self.call_model(self._get_prompt())
            self.model_name.set(original)
            self.set_text(f"=== MODEL COMPARISON ===\n\n--- {original} ---\n{reply1}\n\n--- {second} ---\n{reply2}")
            self.set_status("Comparison done")
        except Exception as e:
            self.model_name.set(original)
            messagebox.showerror("Error", str(e))
            self.set_status("Comparison failed")

    def _get_prompt(self):
        logic_text = "\n".join(f"- {v}" for v in self.core_logic.values())
        return f"""Analyze strictly within the Langlands framework below. Do not go outside it.

{logic_text}

Problem:
{self.problem_text}

Output exactly in this format:
STEP 1: [title]
Explanation: ...
Formula: ...

STEP 2: [title]
Explanation: ...
Formula: ...

STEP 3: [title]
Explanation: ...
Formula: ...

CONCLUSION: ...
"""

    def query_lmfdb(self):
        label = simpledialog.askstring("LMFDB", "Elliptic curve label (e.g. 11a1) or leave empty for rank=1 search:", initialvalue="11a1")
        if label is None:
            return
        self.set_status("Querying LMFDB...")
        try:
            if not label.strip():
                url = "https://www.lmfdb.org/api/ec_curvedata/?rank=i1&_format=json&_limit=5"
            else:
                url = f"https://www.lmfdb.org/api/ec_curvedata/?lmfdb_label={label}&_format=json"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode())
            if not data or not isinstance(data, list) or len(data) == 0:
                self.set_text(f"No data found.\nTry 11a1, 37a1 or leave empty for rank=1 examples.")
                self.set_status("No LMFDB data")
                return
            text = "=== LMFDB RESULTS ===\n\n"
            for curve in data[:5]:
                text += f"Label: {curve.get('lmfdb_label', 'N/A')}\n"
                text += f"Conductor: {curve.get('conductor', 'N/A')} | Rank: {curve.get('rank', 'N/A')}\n"
                text += f"Analytic Rank: {curve.get('analytic_rank', 'N/A')}\n\n"
            self.set_text(text)
            self.set_status(f"LMFDB: {len(data)} results")
        except Exception as e:
            messagebox.showerror("LMFDB Error", str(e))
            self.set_status("LMFDB error")

    def edit_problem(self):
        new = simpledialog.askstring("Problem", "Write your problem:", initialvalue=self.problem_text)
        if new is not None:
            self.problem_text = new
            self.set_text("Problem:\n\n" + self.problem_text)
            self.set_status("Problem updated")

    def analyze_with_model(self):
        if not self.problem_text.strip():
            messagebox.showwarning("Warning", "Write a problem first.")
            return
        try:
            self.set_status("Analyzing with model...")
            self.set_text("Thinking...")
            self.root.update()
            reply = self.call_model(self._get_prompt())
            self.set_text(f"=== ANALYSIS ({self.selected_model.get()} / {self.model_name.get()}) ===\n\n{reply}")
            self.parse_steps(reply)
            self.history.append({"time": datetime.now().isoformat(), "problem": self.problem_text, "reply": reply})
            self.set_status("Analysis complete")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.set_status("Analysis failed")

    def auto_process_formulas(self):
        if not self.steps:
            messagebox.showinfo("Info", "No steps yet. Run Analyze first.")
            return
        results = []
        for i, step in enumerate(self.steps):
            formula = step.get("formula", "")
            if formula:
                try:
                    processed = self._sympy_process(formula)
                    results.append(f"Step {i+1}: {formula}\n→ {processed}\n")
                except:
                    results.append(f"Step {i+1}: Could not process '{formula}'\n")
        self.set_text("=== AUTO FORMULA PROCESSING ===\n\n" + "\n".join(results))
        self.set_status("Formulas processed")

    def process_formula(self):
        formula = simpledialog.askstring("Formula", "Enter formula:")
        if formula:
            try:
                result = self._sympy_process(formula)
                self.set_text("=== FORMULA RESULT ===\n\n" + result)
                self.set_status("Formula processed")
            except Exception as e:
                messagebox.showerror("Error", str(e))
                self.set_status("Formula error")

    def _sympy_process(self, formula: str) -> str:
        n, k, epsilon = symbols('n k epsilon', positive=True, real=True)
        clean = formula.replace("ε", "epsilon").replace("n^{k/2+ε}", "n**(k/2 + epsilon)")
        # Better cleaning for common patterns
        clean = re.sub(r'n\^\((.*?)\)', r'n**(\1)', clean)
        clean = clean.replace("^", "**")
        try:
            expr = parse_expr(clean, local_dict={"n": n, "k": k, "epsilon": epsilon}, transformations='all')
        except:
            expr = sympify(clean, locals={"n": n, "k": k, "epsilon": epsilon})
        simplified = simplify(expr)
        num = N(simplified.subs({k: 2, epsilon: 0.01, n: 100}))
        return f"Simplified: {simplified}\nExample (k=2, ε=0.01, n=100): {num}"

    def visualize_ramanujan(self):
        try:
            k = float(simpledialog.askstring("Weight", "Weight k:", initialvalue="2"))
            eps = float(simpledialog.askstring("Epsilon", "ε:", initialvalue="0.01"))
            ns = list(range(1, 51))
            bounds = [n ** (k/2 + eps) for n in ns]
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.plot(ns, bounds, label=f"n^(k/2+ε)")
            ax.set_title("Ramanujan-Selberg Bound")
            ax.set_xlabel("n")
            ax.set_ylabel("Bound")
            ax.legend()
            ax.grid(True)
            win = tk.Toplevel(self.root)
            win.title("Ramanujan Bound")
            canvas = FigureCanvasTkAgg(fig, master=win)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            self.set_status("Bound visualized")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def save_session(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if path:
            data = {"problem": self.problem_text, "steps": self.steps, "history": self.history}
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Saved", path)
            self.set_status(f"Saved {os.path.basename(path)}")

    def load_session(self):
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if path:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            self.problem_text = data.get("problem", "")
            self.steps = data.get("steps", [])
            self.history = data.get("history", [])
            self.set_text("Session loaded.\n\nProblem:\n" + self.problem_text)
            self.set_status(f"Loaded {os.path.basename(path)}")

    def parse_steps(self, reply: str):
        self.steps = []
        current = {}
        for line in reply.splitlines():
            line = line.strip()
            if line.startswith("STEP"):
                if current: self.steps.append(current)
                current = {"title": line, "content": "", "formula": ""}
            elif line.startswith("Explanation:"):
                current["content"] = line.split(":", 1)[1].strip() if ":" in line else ""
            elif line.startswith("Formula:"):
                current["formula"] = line.split(":", 1)[1].strip() if ":" in line else ""
        if current: self.steps.append(current)

    def generate_result(self):
        text = f"=== RESULT ===\nModel: {self.selected_model.get()} ({self.model_name.get()})\n\n"
        text += f"Problem:\n{self.problem_text}\n\n"
        text += "Framework:\n" + "\n".join(f"• {v}" for v in self.core_logic.values()) + "\n\n"
        for s in self.steps:
            text += f"{s.get('title','')}\n{s.get('content','')}\nFormula: {s.get('formula','')}\n\n"
        self.set_text(text)
        self.set_status("Result generated")

    def show_core_logic(self):
        text = "=== CORE LOGIC (constantterm/gln inspired) ===\n\n"
        for k, v in self.core_logic.items():
            text += f"• {k}: {v}\n"
        text += "\nExternal: SageMath, LMFDB, PARI/GP"
        self.set_text(text)
        self.set_status("Core logic shown")

if __name__ == "__main__":
    root = tk.Tk()
    app = LanglandsModelGUI(root)
    root.mainloop()
