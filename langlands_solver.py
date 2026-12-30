import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk, simpledialog, filedialog
import json
import urllib.request
import urllib.error
import sympy as sp
from sympy import symbols, simplify, N, parse_expr
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import subprocess
from datetime import datetime

class LanglandsModelGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Langlands Solver Pro")
        self.root.geometry("1100x820")
        self.root.configure(bg="#f7f7f7")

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

    def build_ui(self):
        settings = tk.LabelFrame(self.root, text="Model & API Settings", bg="#f7f7f7", font=("Arial", 10, "bold"))
        settings.pack(fill=tk.X, padx=12, pady=6)

        tk.Label(settings, text="Provider:", bg="#f7f7f7").grid(row=0, column=0, padx=6, pady=4, sticky="w")
        provider = ttk.Combobox(settings, textvariable=self.selected_model,
                                values=["OpenAI", "Anthropic", "Ollama", "Custom API"], state="readonly", width=16)
        provider.grid(row=0, column=1, padx=6, pady=4)
        provider.bind("<<ComboboxSelected>>", lambda e: self.update_model_hint())

        tk.Label(settings, text="Model:", bg="#f7f7f7").grid(row=0, column=2, padx=6, pady=4, sticky="w")
        tk.Entry(settings, textvariable=self.model_name, width=20).grid(row=0, column=3, padx=6, pady=4)

        tk.Label(settings, text="API Key:", bg="#f7f7f7").grid(row=1, column=0, padx=6, pady=4, sticky="w")
        tk.Entry(settings, textvariable=self.api_key, width=38, show="*").grid(row=1, column=1, columnspan=2, padx=6, pady=4, sticky="w")

        tk.Label(settings, text="Endpoint:", bg="#f7f7f7").grid(row=1, column=3, padx=6, pady=4, sticky="w")
        tk.Entry(settings, textvariable=self.custom_endpoint, width=32).grid(row=1, column=4, padx=6, pady=4)

        tk.Button(settings, text="Test Connection", command=self.test_connection, bg="#1976D2", fg="white").grid(row=0, column=4, padx=6, pady=4)

        btn_frame = tk.Frame(self.root, bg="#f7f7f7")
        btn_frame.pack(fill=tk.X, padx=12, pady=4)

        buttons = [
            ("Edit Problem", self.edit_problem, "#0288D1"),
            ("Analyze", self.analyze_with_model, "#7B1FA2"),
            ("Compare Models", self.compare_models, "#4A148C"),
            ("Auto Process Formulas", self.auto_process_formulas, "#5E35B1"),
            ("Process Formula", self.process_formula, "#6A1B9A"),
            ("Visualize Bound", self.visualize_ramanujan, "#00838F"),
            ("LMFDB Query", self.query_lmfdb, "#00695C"),
            ("Run Sage", self.run_sage, "#1B5E20"),
            ("Save Session", self.save_session, "#388E3C"),
            ("Load Session", self.load_session, "#2E7D32"),
            ("Generate Result", self.generate_result, "#F57C00"),
            ("Show Logic", self.show_core_logic, "#EF6C00"),
        ]

        for text, cmd, color in buttons:
            tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white", font=("Arial", 9)).pack(side=tk.LEFT, padx=2)

        self.text = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, font=("Consolas", 11))
        self.text.pack(padx=15, pady=8, fill=tk.BOTH, expand=True)

        self.set_text("Langlands Solver Pro\n\n"
                      "Fixed framework always enforced.\n"
                      "Features: Model comparison, SageMath runner, LMFDB, SymPy, visualization.\n\n"
                      "SageMath must be installed and in PATH for the Run Sage button.")

    def set_text(self, content):
        self.text.config(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, content)
        self.text.config(state=tk.DISABLED)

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
            reply = self.call_model("Reply with: Connection successful")
            messagebox.showinfo("Success", reply[:200])
        except Exception as e:
            messagebox.showerror("Error", str(e))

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

    def compare_models(self):
        if not self.problem_text.strip():
            messagebox.showwarning("Warning", "Write a problem first.")
            return
        second = simpledialog.askstring("Compare", "Second model name (e.g. gpt-4o-mini or claude-3-5-sonnet):")
        if not second:
            return
        original = self.model_name.get()
        try:
            self.set_text("Comparing models...")
            self.root.update()
            self.model_name.set(original)
            reply1 = self.call_model(self._get_prompt())
            self.model_name.set(second)
            reply2 = self.call_model(self._get_prompt())
            self.model_name.set(original)
            text = f"=== MODEL COMPARISON ===\n\n--- {original} ---\n{reply1}\n\n--- {second} ---\n{reply2}"
            self.set_text(text)
        except Exception as e:
            self.model_name.set(original)
            messagebox.showerror("Error", str(e))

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

    def run_sage(self):
        code = simpledialog.askstring("SageMath", "Enter Sage code (e.g. EllipticCurve('11a1').rank()):", initialvalue="EllipticCurve('11a1').rank()")
        if not code:
            return
        try:
            result = subprocess.run(["sage", "-c", code], capture_output=True, text=True, timeout=60)
            output = result.stdout or result.stderr
            self.set_text(f"=== SAGE OUTPUT ===\n\n{output}\n\n(If this failed, make sure 'sage' is in your PATH.)")
        except FileNotFoundError:
            messagebox.showerror("Sage", "SageMath not found. Install it and make sure 'sage' is in PATH.")
        except Exception as e:
            messagebox.showerror("Sage Error", str(e))

    def query_lmfdb(self):
        label = simpledialog.askstring("LMFDB", "Elliptic curve label (e.g. 11a1 or 37a1):", initialvalue="11a1")
        if not label:
            return
        try:
            url = f"https://www.lmfdb.org/api/ec_curvedata/?lmfdb_label={label}&_format=json"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode())
            if not data or not isinstance(data, list) or len(data) == 0:
                self.set_text(f"No data found for {label}\nTry labels like 11a1, 37a1, 389a1")
                return
            curve = data[0]
            text = f"=== LMFDB Elliptic Curve: {label} ===\n\n"
            text += f"Conductor: {curve.get('conductor', 'N/A')}\n"
            text += f"Rank: {curve.get('rank', 'N/A')}\n"
            text += f"Analytic Rank: {curve.get('analytic_rank', 'N/A')}\n"
            text += f"Torsion: {curve.get('torsion', 'N/A')}\n"
            text += f"j-invariant: {curve.get('jinv', 'N/A')}\n"
            text += f"LMFDB Label: {curve.get('lmfdb_label', label)}\n\n"
            text += "Data from LMFDB. For deeper analysis use SageMath."
            self.set_text(text)
        except Exception as e:
            messagebox.showerror("LMFDB Error", str(e))

    def edit_problem(self):
        new = simpledialog.askstring("Problem", "Write your problem:", initialvalue=self.problem_text)
        if new is not None:
            self.problem_text = new
            self.set_text("Problem:\n\n" + self.problem_text)

    def analyze_with_model(self):
        if not self.problem_text.strip():
            messagebox.showwarning("Warning", "Write a problem first.")
            return
        try:
            self.set_text("Thinking...")
            self.root.update()
            reply = self.call_model(self._get_prompt())
            self.set_text(f"=== ANALYSIS ({self.selected_model.get()} / {self.model_name.get()}) ===\n\n{reply}")
            self.parse_steps(reply)
            self.history.append({"time": datetime.now().isoformat(), "problem": self.problem_text, "reply": reply})
        except Exception as e:
            messagebox.showerror("Error", str(e))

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
                    results.append(f"Step {i+1} Formula:\n{formula}\n→ {processed}\n")
                except:
                    results.append(f"Step {i+1}: Could not process '{formula}'\n")
        self.set_text("=== AUTO FORMULA PROCESSING ===\n\n" + "\n".join(results))

    def process_formula(self):
        formula = simpledialog.askstring("Formula", "Enter formula (e.g. n**(k/2 + epsilon)):")
        if formula:
            try:
                result = self._sympy_process(formula)
                self.set_text("=== FORMULA RESULT ===\n\n" + result)
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _sympy_process(self, formula: str) -> str:
        n, k, epsilon = symbols('n k epsilon', positive=True, real=True)
        expr = parse_expr(formula.replace("ε", "epsilon").replace("n^{k/2+ε}", "n**(k/2 + epsilon)"), local_dict={"n": n, "k": k, "epsilon": epsilon})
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
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def save_session(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if path:
            data = {"problem": self.problem_text, "steps": self.steps, "history": self.history}
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Saved", path)

    def load_session(self):
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if path:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            self.problem_text = data.get("problem", "")
            self.steps = data.get("steps", [])
            self.history = data.get("history", [])
            self.set_text("Session loaded.\n\nProblem:\n" + self.problem_text)

    def parse_steps(self, reply: str):
        self.steps = []
        current = {}
        for line in reply.splitlines():
            if line.startswith("STEP"):
                if current: self.steps.append(current)
                current = {"title": line.strip(), "content": "", "formula": ""}
            elif line.startswith("Explanation:"):
                current["content"] = line.split(":", 1)[1].strip()
            elif line.startswith("Formula:"):
                current["formula"] = line.split(":", 1)[1].strip()
        if current: self.steps.append(current)

    def generate_result(self):
        text = f"=== RESULT ===\nModel: {self.selected_model.get()} ({self.model_name.get()})\n\n"
        text += f"Problem:\n{self.problem_text}\n\n"
        text += "Framework:\n" + "\n".join(f"• {v}" for v in self.core_logic.values()) + "\n\n"
        for s in self.steps:
            text += f"{s.get('title','')}\n{s.get('content','')}\nFormula: {s.get('formula','')}\n\n"
        self.set_text(text)

    def show_core_logic(self):
        text = "=== CORE LOGIC (constantterm/gln inspired) ===\n\n"
        for k, v in self.core_logic.items():
            text += f"• {k}: {v}\n"
        text += "\nExternal tools: SageMath, LMFDB, PARI/GP"
        self.set_text(text)

if __name__ == "__main__":
    root = tk.Tk()
    app = LanglandsModelGUI(root)
    root.mainloop()
