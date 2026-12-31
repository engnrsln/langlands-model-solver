"""Offline Tk regression. Run on a desktop or with xvfb-run."""
import time
import tkinter as tk
from unittest.mock import patch
import threading
from PIL import ImageGrab
from langlands_solver import LanglandsModelGUI
from exploration import explorer


def wait(root, predicate):
    end = time.monotonic() + 20
    while time.monotonic() < end:
        root.update()
        if predicate():
            return
        time.sleep(.03)
    raise RuntimeError("Desktop check timed out")


def capture(win, filename):
    win.update()
    x, y = win.winfo_rootx(), win.winfo_rooty()
    ImageGrab.grab(bbox=(x, y, x+win.winfo_width(), y+win.winfo_height())).save(filename)


if __name__ == "__main__":
    root = tk.Tk()
    app = LanglandsModelGUI(root)
    root.geometry("1200x760")
    root.update()
    assert app.guide.frame.winfo_ismapped() and not app.expert.winfo_ismapped()
    app.show_expert()
    root.update()
    for frame in app.expert.winfo_children():
        for button in frame.winfo_children():
            if isinstance(button, tk.Button):
                assert button.winfo_ismapped(), button.cget("text")
    app.problem_text = "Explain the Selberg conjecture and the role of Maass forms."
    app.find_sources()
    capture(root, "sources.png")
    unblocked = threading.Event()
    app.background(lambda: unblocked.wait(3), lambda _: app.set_text("stale"))
    app.cancel_job()
    wait(root, lambda: not app.busy)
    unblocked.set()
    app.background(lambda: "current", app.set_text)
    wait(root, lambda: not app.busy)
    assert app.text.get("1.0", "end").strip() == "current"
    with patch("langlands_solver.simpledialog.askstring", return_value="2*n^((k-1)/2)"):
        app.typeset()
    root.update()
    win = explorer(root)
    wait(root, lambda: any("samples" in str(w.cget("text")) for w in win.winfo_children()
                           if w.winfo_class() == "TLabel"))
    capture(win, "critical-line.png")
    root.destroy()
    app.pool.shutdown()
    print("Desktop checks passed")
