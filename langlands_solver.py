import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk, simpledialog
import json
import urllib.request
import urllib.error
import sympy as sp
from sympy import symbols, simplify, N, parse_expr

class LanglandsModelGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Langlands Tabanlı Model Destekli Çözücü + Hesaplama")
        self.root.geometry("1000x760")
        self.root.configure(bg="#f7f7f7")

        # Fixed logic framework extracted from constantterm/gln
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

        self.build_ui()

    def build_ui(self):
        settings = tk.LabelFrame(self.root, text="Model and API Settings", bg="#f7f7f7", font=("Arial", 10, "bold"))
        settings.pack(fill=tk.X, padx=12, pady=6)

        tk.Label(settings, text="Provider:", bg="#f7f7f7").grid(row=0, column=0, padx=6, pady=4, sticky="w")
        provider = ttk.Combobox(settings, textvariable=self.selected_model,
                                values=["OpenAI", "Anthropic", "Ollama", "Custom API"], state="readonly", width=18)
        provider.grid(row=0, column=1, padx=6, pady=4)
        provider.bind("<<ComboboxSelected>>", lambda e: self.update_model_hint())

        tk.Label(settings, text="Model Name:", bg="#f7f7f7").grid(row=0, column=2, padx=6, pady=4, sticky="w")
        tk.Entry(settings, textvariable=self.model_name, width=22).grid(row=0, column=3, padx=6, pady=4)

        tk.Label(settings, text="API Key:", bg="#f7f7f7").grid(row=1, column=0, padx=6, pady=4, sticky="w")
        tk.Entry(settings, textvariable=self.api_key, width=40, show="*").grid(row=1, column=1, columnspan=2, padx=6, pady=4, sticky="w")

        tk.Label(settings, text="Endpoint (Ollama/Custom):", bg="#f7f7f7").grid(row=1, column=3, padx=6, pady=4, sticky="w")
        tk.Entry(settings, textvariable=self.custom_endpoint, width=35).grid(row=1, column=4, padx=6, pady=4)

        tk.Button(settings, text="Test Connection", command=self.test_connection, bg="#1976D2", fg="white").grid(row=0, column=4, padx=6, pady=4)

        btn_frame = tk.Frame(self.root, bg="#f7f7f7")
        btn_frame.pack(fill=tk.X, padx=12, pady=4)

        tk.Button(btn_frame, text="Edit Problem", command=self.edit_problem, bg="#0288D1", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Analyze with Model", command=self.analyze_with_model, bg="#7B1FA2", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Process Formula (SymPy)", command=self.process_formula, bg="#5E35B1", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Generate Written Result", command=self.generate_result, bg="#388E3C", fg="white").pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Show Core Logic", command=self.show_core_logic, bg="#F57C00", fg="white").pack(side=tk.LEFT, padx=4)

        self.text = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, font=("Consolas", 11))
        self.text.pack(padx=15, pady=8, fill=tk.BOTH, expand=True)

        self.set_text("Select a model provider, enter API key, and write a problem.\n\n"
                      "Analysis always uses the following fixed framework:\n" +
                      "\n".join(f"• {v}" for v in self.core_logic.values()) +
                      "\n\nFor full Langlands computations (modular forms, L-functions), use SageMath externally.\n"
                      "This tool uses SymPy for basic symbolic formula processing.")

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
            self.custom_endpoint.set("http://localhost:11434/api/generate")

    def test_connection(self):
        try:
            reply = self.call_model("Hello, just reply with 'Connection successful'.")
            messagebox.showinfo("Success", f"Model replied:\n{reply[:200]}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def call_model(self, prompt: str) -> str:
        provider = self.selected_model.get()
        key = self.api_key.get().strip()
        model = self.model_name.get().strip()

        if provider == "OpenAI":
            if not key:
                raise ValueError("OpenAI API key required.")
            url = "https://api.openai.com/v1/chat/completions"
            data = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3
            }
            req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json"
            })
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode())
                return result["choices"][0]["message"]["content"]

        elif provider == "Anthropic":
            if not key:
                raise ValueError("Anthropic API key required.")
            url = "https://api.anthropic.com/v1/messages"
            data = {
                "model": model,
                "max_tokens": 1024,
                "messages": [{"role": "user", "content": prompt}]
            }
            req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={
                "x-api-key": key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json"
            })
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode())
                return result["content"][0]["text"]

        elif provider == "Ollama":
            url = self.custom_endpoint.get().strip()
            data = {"model": model, "prompt": prompt, "stream": False}
            req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                result = json.loads(resp.read().decode())
                return result.get("response", "")

        else:
            url = self.custom_endpoint.get().strip()
            data = {"prompt": prompt, "model": model}
            headers = {"Content-Type": "application/json"}
            if key:
                headers["Authorization"] = f"Bearer {key}"
            req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers)
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode())
                return result.get("response") or result.get("text") or str(result)

    def edit_problem(self):
        new = simpledialog.askstring("Problem", "Write your problem:", initialvalue=self.problem_text)
        if new is not None:
            self.problem_text = new
            self.set_text("Problem:\n\n" + self.problem_text)

    def analyze_with_model(self):
        if not self.problem_text.strip():
            messagebox.showwarning("Warning", "Please write a problem first.")
            return

        logic_text = "\n".join(f"- {v}" for v in self.core_logic.values())
        prompt = f"""You are a mathematics assistant. Analyze the following problem within the Langlands program framework.

You must use this fixed logic framework (do not go outside it):
{logic_text}

Problem:
{self.problem_text}

Output format (write exactly in this structure):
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
        try:
            self.set_text("Model is thinking...")
            self.root.update()
            reply = self.call_model(prompt)
            self.set_text(f"=== MODEL ANALYSIS ({self.selected_model.get()} / {self.model_name.get()}) ===\n\n{reply}")
            self.parse_steps(reply)
        except Exception as e:
            messagebox.showerror("Error", f"Model call failed:\n{e}")

    def process_formula(self):
        formula = simpledialog.askstring("Process Formula", "Enter a formula to process with SymPy (e.g. n**(k/2 + epsilon)):")
        if not formula:
            return
        try:
            n, k, epsilon = symbols('n k epsilon', positive=True, real=True)
            expr = parse_expr(formula, local_dict={'n': n, 'k': k, 'epsilon': epsilon})
            simplified = simplify(expr)
            numerical = N(simplified.subs({k: 2, epsilon: 0.01, n: 100}))
            result = f"Input: {formula}\nSimplified: {simplified}\nNumerical example (k=2, ε=0.01, n=100): {numerical}"
            self.set_text("=== SYMPY FORMULA PROCESSING ===\n\n" + result +
                          "\n\nNote: For full Langlands calculations (modular forms, L-functions, elliptic curves),\n"
                          "use SageMath (https://www.sagemath.org/) or LMFDB (https://www.lmfdb.org/).")
        except Exception as e:
            messagebox.showerror("Error", f"Could not process formula:\n{e}")

    def parse_steps(self, reply: str):
        self.steps = []
        lines = reply.splitlines()
        current = {}
        for line in lines:
            if line.startswith("STEP"):
                if current:
                    self.steps.append(current)
                current = {"title": line.strip(), "content": "", "formula": ""}
            elif line.startswith("Explanation:"):
                current["content"] = line.split(":", 1)[1].strip()
            elif line.startswith("Formula:"):
                current["formula"] = line.split(":", 1)[1].strip()
        if current:
            self.steps.append(current)

    def generate_result(self):
        text = "=== WRITTEN RESULT ===\n\n"
        text += f"Model: {self.selected_model.get()} ({self.model_name.get()})\n\n"
        text += f"Problem:\n{self.problem_text}\n\n"
        text += "Core Logic Framework Used:\n"
        for v in self.core_logic.values():
            text += f"• {v}\n"
        if self.steps:
            text += "\nSteps Generated by the Model:\n"
            for s in self.steps:
                text += f"{s.get('title','')}\n  {s.get('content','')}\n  Formula: {s.get('formula','')}\n\n"
        text += "\nFor actual numerical/symbolic Langlands-related computations, use SageMath."
        self.set_text(text)

    def show_core_logic(self):
        text = "=== FIXED LOGIC FRAMEWORK ===\n(from constantterm/gln)\n\n"
        for k, v in self.core_logic.items():
            text += f"• {k}:\n  {v}\n\n"
        text += "Recommended external tools for computations:\n"
        text += "- SageMath: modular forms, L-functions, elliptic curves\n"
        text += "- LMFDB: database of L-functions and modular forms\n"
        text += "- PARI/GP (via Sage): fast number theory calculations"
        self.set_text(text)

if __name__ == "__main__":
    root = tk.Tk()
    app = LanglandsModelGUI(root)
    root.mainloop()
