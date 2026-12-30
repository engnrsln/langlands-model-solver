"""Numerical samples on the critical line. No zero certification."""
from math import isfinite
import mpmath

SERIES = {"Riemann zeta": None, "Dirichlet beta": [0, 1, 0, -1]}


def sample(name, start, stop, digits=25, count=161):
    if name not in SERIES or not (0 <= start < stop <= 100 and
                                   15 <= digits <= 50 and 2 <= count <= 501):
        raise ValueError("Use 0 ≤ start < end ≤ 100 and 15–50 decimal places")
    ctx = mpmath.mp.clone()
    ctx.dps = digits
    chi = SERIES[name]
    values = []
    for i in range(count):
        t = ctx.mpf(start) + (ctx.mpf(stop)-start)*i/(count-1)
        s = ctx.mpc("0.5", t)
        value = ctx.zeta(s) if chi is None else ctx.dirichlet(s, chi)
        values.append((float(t), float(abs(value))))
    if not all(isfinite(y) for _, y in values):
        raise ValueError("Non-finite sample")
    return values


def explorer(parent):
    import tkinter as tk
    from tkinter import ttk
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
    from concurrent.futures import ThreadPoolExecutor

    window = tk.Toplevel(parent)
    window.title("L-functions • Critical line")
    window.geometry("900x620")
    pool = ThreadPoolExecutor(max_workers=1)
    window.protocol("WM_DELETE_WINDOW", lambda: (pool.shutdown(wait=False, cancel_futures=True), window.destroy()))
    bar = ttk.Frame(window, padding=10)
    bar.pack(fill="x")
    series = ttk.Combobox(bar, values=list(SERIES), state="readonly", width=18)
    series.current(0)
    series.pack(side="left")
    entries = []
    for label, default in (("Start", "0"), ("End", "35"), ("Digits", "25")):
        ttk.Label(bar, text=label).pack(side="left", padx=8)
        entry = ttk.Entry(bar, width=6)
        entry.insert(0, default)
        entry.pack(side="left")
        entries.append(entry)
    status = ttk.Label(window, padding=6)
    status.pack(side="bottom")
    figure = Figure(figsize=(8, 4), layout="constrained")
    ax = figure.subplots()
    canvas = FigureCanvasTkAgg(figure, master=window)
    NavigationToolbar2Tk(canvas, window)
    canvas.get_tk_widget().pack(fill="both", expand=True)

    def render():
        try:
            name = series.get()
            lo, hi, digits = float(entries[0].get()), float(entries[1].get()), int(entries[2].get())
        except ValueError:
            status.config(text="Enter numeric endpoints and an integer precision.")
            return
        draw.config(state="disabled")
        status.config(text="Computing…")
        future = pool.submit(sample, name, lo, hi, digits)

        def poll():
            if not future.done():
                window.after(70, poll)
                return
            draw.config(state="normal")
            try:
                data = future.result()
            except Exception as exc:
                status.config(text=str(exc))
                return
            ax.clear()
            x, y = zip(*data)
            ax.plot(x, y, color="#166787", linewidth=2)
            ax.fill_between(x, y, alpha=.12, color="#166787")
            ax.set(xlabel="t", ylabel="Absolute value", ylim=(0, max(y)*1.12))
            formula = r"$|\zeta(\frac{1}{2}+it)|$" if SERIES[name] is None else r"$|L(\frac{1}{2}+it,\chi_{-4})|$"
            ax.set_title(formula, fontsize=17)
            ax.grid(alpha=.25)
            canvas.draw()
            status.config(text=f"mpmath {mpmath.__version__} • {len(data)} samples • {digits} working digits • "
                          "uncompleted L-function • sampled minima do not certify zeros")
        poll()

    draw = ttk.Button(bar, text="Plot", command=render)
    draw.pack(side="right")
    render()
    return window
