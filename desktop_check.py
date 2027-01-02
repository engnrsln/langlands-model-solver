"""Offline Tk regression. Run on a desktop or with xvfb-run."""
from pathlib import Path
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
    Path(filename).parent.mkdir(parents=True, exist_ok=True)
    ImageGrab.grab(bbox=(x, y, x+win.winfo_width(), y+win.winfo_height())).save(filename)


def visible(parent, kind):
    for child in parent.winfo_children():
        if isinstance(child, kind) and child.winfo_ismapped():
            yield child
        yield from visible(child, kind)


def guided_screens(app, language):
    root = app.root
    t = app.guide.t

    def click(label):
        button = next(w for w in visible(root, (tk.Button, tk.Radiobutton))
                      if w.cget("text") == t(label))
        button.invoke()
        root.update()

    root.geometry("1000x660")
    root.update()
    if language == "en":
        click("English")
    folder = Path("docs") / language
    question = ("I have 20 batches. Can a random sample of 5 estimate the total number of defects?"
                if language == "en" else "20 üretim partisinden rastgele 5 tanesini inceledim. Toplam hata sayısını tahmin edebilir miyim?")
    app.guide.question_input.insert("1.0", question)
    click("Yol öner")
    capture(root, folder / "goals.png")
    click("Öneriyi kullan")
    assert app.guide.kind == "sample"
    assert all(not w.get("1.0", "end-1c") for w in app.guide.measurements)
    click("←  Geri")
    app.guide.question_input.delete("1.0", "end")
    click("Verimi açıkla")
    from tabular.ui import EXAMPLE as table_example
    inspector = app.guide.inspector
    inspector.load(table_example)
    inspector.suggest()
    inspector.preview()
    inspector.run.invoke()
    assert inspector.report["result"]["q1"] == "175"
    capture(inspector.win, folder / "distribution.png")
    inspector.question.set("Compare group means" if language == "en" else "Grupları karşılaştır")
    inspector.suggest()
    inspector.preview()
    inspector.run.invoke()
    assert inspector.report["result"]["difference"] == "250"
    capture(inspector.win, folder / "table.png")
    inspector.follow.invoke()
    dialog = inspector.follow_dialog
    for key,value in dict(direction=">",threshold="200",minimum=3,tests=1,
                          bias="Only daytime samples" if language=="en" else "Yalnız gündüz ölçümleri",
                          alternative="Different devices" if language=="en" else "Farklı cihazlar").items():
        dialog.fields[key].set(value)
    capture(dialog.win,folder / "followup.png")
    with patch.object(dialog,"save",return_value=True):
        dialog.save_plan()
    with patch("tabular.followup_ui.filedialog.askopenfilename",
               return_value=table_example.with_name("measurement-followup.csv")):
        dialog.load()
    dialog.run.invoke()
    assert dialog.result["status"] == "missed" and dialog.result["gap"] == "-10"
    dialog.win.destroy()
    inspector.follow.invoke()
    dialog = inspector.follow_dialog
    for key,value in dict(direction=">",threshold="200",minimum=4,tests=2,
                          bias="Dropout" if language=="en" else "Katılım kaybı",
                          alternative="Temperature" if language=="en" else "Sıcaklık").items():
        dialog.fields[key].set(value)
    dialog.review_study()
    review = dialog.study_dialog
    for box in review.answers.values():
        box.current(1)
    review.challenge.insert(0,"A similar change in control" if language=="en" else "Kontrol grubunda benzer değişim")
    with patch("tabular.assignment_ui.filedialog.askopenfilename",return_value=table_example.with_name("assignments.csv")):
        review.open()
    capture(review.win,folder / "study.png")
    review.apply()
    with patch.object(dialog,"save",return_value=True):
        dialog.save_plan()
    with patch("tabular.followup_ui.filedialog.askopenfilename",return_value=table_example.with_name("assigned-readings.csv")):
        dialog.load()
    dialog.run.invoke()
    assert dialog.result["status"]=="missed" and dialog.result["study"]["test"]["extreme"]==2
    capture(dialog.win,folder / "assignment.png")
    dialog.win.destroy()
    inspector.question.set("")
    inspector.method.current(inspector.method_keys.index("median"))
    inspector.preview()
    inspector.run.invoke()
    inspector.follow.invoke()
    dialog = inspector.follow_dialog
    for key,value in dict(direction=">",threshold="200",minimum=6,tests=1,
                          bias="Daytime only" if language=="en" else "Yalnız gündüz",
                          alternative="Device change" if language=="en" else "Cihaz değişikliği").items():
        dialog.fields[key].set(value)
    dialog.design.toggle.invoke()
    for var in dialog.design.confirmations.values():
        var.set(True)
    dialog.design.population.set("Synthetic readings" if language=="en" else "Yapay ölçümler")
    dialog.design.sizes[0].set("6")
    with patch.object(dialog,"save",return_value=True):
        dialog.save_plan()
    with patch("tabular.followup_ui.filedialog.askopenfilename",
               return_value=table_example.with_name("measurement-followup.csv")):
        dialog.load()
    dialog.run.invoke()
    assert dialog.result["status"] == "met" and dialog.result["interval"]["relative_to_threshold"] == "includes"
    capture(dialog.win,folder / "interval.png")
    dialog.win.destroy()
    inspector.load(table_example.with_name("sites-first.csv"))
    inspector.controls[2][1].set("ms")
    inspector.method.current(inspector.method_keys.index("compare"))
    inspector.preview()
    inspector.run.invoke()
    inspector.follow.invoke()
    dialog = inspector.follow_dialog
    for key,value in dict(cluster="site",direction=">",threshold=6,minimum=2,tests=1,
                          bias="Site closure" if language=="en" else "Merkez kapanması",
                          alternative="Equipment" if language=="en" else "Donanım").items():
        dialog.fields[key].set(value)
    dialog.review_study()
    review = dialog.study_dialog
    assert "membership_fixed" in review.answers
    for box in review.answers.values():
        box.current(1)
    review.challenge.insert(0,"Similar delays in control" if language=="en" else "Kontrol grubunda benzer gecikmeler")
    with patch("tabular.assignment_ui.filedialog.askopenfilename",
               return_value=table_example.with_name("sites-assigned.csv")):
        review.open()
    capture(review.win,folder / "sites-plan.png")
    review.apply()
    with patch.object(dialog,"save",return_value=True):
        dialog.save_plan()
    with patch("tabular.followup_ui.filedialog.askopenfilename",return_value=table_example.with_name("sites-next.csv")):
        dialog.load()
    dialog.run.invoke()
    assert dialog.result["study"]["test"]["p"]=="1/3"
    capture(dialog.win,folder / "sites.png")
    dialog.win.destroy()
    inspector.load(table_example.with_name("blocks-first.csv"))
    inspector.controls[2][1].set("ms")
    inspector.method.current(inspector.method_keys.index("compare"))
    inspector.preview()
    inspector.run.invoke()
    inspector.follow.invoke()
    dialog = inspector.follow_dialog
    for key,value in dict(stratum="region",direction=">",threshold=0,minimum=2,tests=1,
                          bias="Missing sites" if language=="en" else "Eksik merkezler",
                          alternative="Equipment" if language=="en" else "Donanım").items():
        dialog.fields[key].set(value)
    dialog.review_study()
    review = dialog.study_dialog
    assert "blocked" in review.answers
    for box in review.answers.values():
        box.current(1)
    review.challenge.insert(0,"Reversal within regions" if language=="en" else "Bölgelerde yön değişimi")
    with patch("tabular.assignment_ui.filedialog.askopenfilename",
               return_value=table_example.with_name("blocks-assigned.csv")):
        review.open()
    review.apply()
    with patch.object(dialog,"save",return_value=True):
        dialog.save_plan()
    with patch("tabular.followup_ui.filedialog.askopenfilename",return_value=table_example.with_name("blocks-next.csv")):
        dialog.load()
    dialog.run.invoke()
    assert dialog.result["study"]["test"]["p"]=="1/150"
    capture(dialog.win,folder / "blocks.png")
    dialog.win.destroy()
    inspector.load(table_example.with_name("devices-first.csv"))
    inspector.controls[2][1].set("ms")
    inspector.method.current(inspector.method_keys.index("mean"))
    inspector.preview()
    inspector.run.invoke()
    inspector.follow.invoke()
    dialog = inspector.follow_dialog
    dialog.fields["cluster"].set("device")
    for key,value in dict(direction=">",threshold="5",minimum=2,tests=1,
                          bias="Offline devices" if language=="en" else "Çevrimdışı cihazlar",
                          alternative="Calibration" if language=="en" else "Kalibrasyon").items():
        dialog.fields[key].set(value)
    with patch.object(dialog,"save",return_value=True):
        dialog.save_plan()
    with patch("tabular.followup_ui.filedialog.askopenfilename",
               return_value=table_example.with_name("devices-next.csv")):
        dialog.load()
    dialog.run.invoke()
    assert dialog.result["equal_units"]["estimate"] == "6"
    capture(dialog.win,folder / "devices.png")
    dialog.win.destroy()
    inspector.follow.invoke()
    dialog = inspector.follow_dialog
    for key,value in dict(cluster="device",direction=">",threshold="5",minimum=2,tests=1,
                          bias="Offline devices" if language=="en" else "Çevrimdışı cihazlar",
                          alternative="Calibration" if language=="en" else "Kalibrasyon").items():
        dialog.fields[key].set(value)
    frame = dialog.frame
    frame.toggle.invoke()
    frame.population.set("Three devices" if language=="en" else "Üç cihaz")
    frame.counts[0][1].insert(0,"3")
    frame.bounds["lower"].set("0")
    frame.bounds["upper"].set("10")
    frame.subset.set(True)
    with patch.object(dialog,"save",return_value=True):
        dialog.save_plan()
    with patch("tabular.followup_ui.filedialog.askopenfilename",
               return_value=table_example.with_name("devices-next.csv")):
        dialog.load()
    dialog.run.invoke()
    assert dialog.result["coverage"]["condition"] == "depends"
    capture(dialog.win,folder / "coverage.png")
    dialog.win.destroy()
    inspector.load(table_example.with_name("paired-first.csv"))
    inspector.controls[2][1].set("ms")
    inspector.controls[4][1].set("phase")
    inspector.method.current(inspector.method_keys.index("compare"))
    inspector.preview()
    inspector.run.invoke()
    inspector.follow.invoke()
    dialog = inspector.follow_dialog
    for key,value in dict(cluster="device",baseline="T0",direction=">",threshold="2",minimum=2,tests=1,
                          bias="Offline devices" if language=="en" else "Çevrimdışı cihazlar",
                          alternative="Temperature" if language=="en" else "Sıcaklık").items():
        dialog.fields[key].set(value)
    with patch.object(dialog,"save",return_value=True):
        dialog.save_plan()
    with patch("tabular.followup_ui.filedialog.askopenfilename",
               return_value=table_example.with_name("paired-next.csv")):
        dialog.load()
    dialog.run.invoke()
    assert dialog.result["pairing"]["estimate"] == "3"
    capture(dialog.win,folder / "paired.png")
    dialog.win.destroy()
    inspector.load(table_example.with_name("series-readings.csv"))
    inspector.question.set("trend" if language == "en" else "eğilim")
    inspector.suggest()
    inspector.axis.set("date")
    inspector.preview()
    inspector.run.invoke()
    assert inspector.report["result"]["change_flags"] == [[6,7,"14"]]
    inspector.plot()
    root.update()
    chart = inspector.chart
    x,y = next(point for point,records in chart.points.items() if records[0][0]==7)
    chart.canvas.event_generate("<Button-1>", x=x, y=y)
    capture(chart.win,folder / "trend.png")
    inspector.load(table_example.with_name("daily-gaps.csv"))
    inspector.suggest()
    inspector.axis.set("date")
    for var, value in zip(inspector.daily_limits, ("0","12")):
        var.set(value)
    inspector.preview()
    inspector.run.invoke()
    assert inspector.report["result"]["daily"]["priority"] == "2024-02-29"
    capture(inspector.win,folder / "gaps.png")
    inspector.load(table_example.with_name("repeated-days.csv"))
    inspector.controls[2][1].set("ms")
    inspector.suggest()
    inspector.axis.set("date")
    inspector.average_days.set(True)
    inspector.preview()
    inspector.run.invoke()
    assert inspector.report["result"]["slope"] == "3/10"
    capture(inspector.win,folder / "repeats.png")
    inspector.load(table_example.with_name("trend-comparison.csv"))
    inspector.suggest()
    inspector.axis.set("date")
    inspector.compare_box.invoke()
    inspector.preview()
    inspector.run.invoke()
    assert inspector.report["result"]["comparison"]["slope"] == "-1"
    capture(inspector.win,folder / "comparison.png")
    inspector.plot()
    capture(inspector.chart.win,folder / "comparison-plot.png")
    inspector.load(None, b"distance;hours\n1;1\n6;3\n2;0", manual=True)
    inspector.question.set("")
    inspector.controls[0][1].set("distance")
    inspector.method.current(1)
    inspector.protocol_button.invoke()
    for key, value in {"measure_unit":"km", "denominator":"hours", "denominator_unit":"h"}.items():
        inspector.protocol_fields[key].set(value)
    root.update()
    capture(inspector.win.grab_current(), folder / "protocol.png")
    inspector.win.grab_current().destroy()
    inspector.win.destroy()
    click("Bölgesel planları karşılaştır")
    from planning.ui import EXAMPLE
    planner = app.guide.planner
    planner.load(EXAMPLE)
    planner.approved.set(True)
    planner.run.invoke()
    assert planner.report["result"]["frontier"] == ["A", "B"]
    capture(planner.win, folder / "regions.png")
    planner.win.destroy()
    click("Bir miktarı tahmin et")
    menu = next(visible(root, tk.OptionMenu))
    menu["menu"].invoke(t("Yarın ne olabilir?"))
    root.update()
    click("Hiçbir şeyim yok, bana yol göster")
    click("Devam et")
    click("Evet")
    click("Sonucu göster")
    assert float(app.guide.flow.estimate) == 40
    capture(root, folder / "forecast.png")
    click("Adımı atla")
    click("Adımı atla")
    click("Yeni araştırma")
    root.geometry("1200x650")
    click("Uzman modu")
    for frame in app.expert.winfo_children():
        for button in frame.winfo_children():
            if isinstance(button, tk.Button):
                assert button.winfo_ismapped(), button.cget("text")
    if language == "tr":
        capture(root, folder / "expert.png")
        click("←  Basit moda dön")


if __name__ == "__main__":
    root = tk.Tk()
    app = LanglandsModelGUI(root)
    root.geometry("1200x760")
    root.update()
    assert app.guide.frame.winfo_ismapped() and not app.expert.winfo_ismapped()
    guided_screens(app, "tr")
    guided_screens(app, "en")
    app.problem_text = "Explain the Selberg conjecture and the role of Maass forms."
    app.find_sources()
    capture(root, "docs/sources.png")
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
    capture(win, "docs/critical-line.png")
    root.destroy()
    app.pool.shutdown()
    print("Desktop checks passed")
