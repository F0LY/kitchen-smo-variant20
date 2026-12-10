"""Compact Tkinter GUI for restaurant kitchen SMO, variant 20."""
import tkinter as tk
from tkinter import ttk, messagebox
from core.simulation_engine import SimulationEngine


class KitchenGUI:
    BG = "#eef2f6"
    BLUE = "#e2efff"
    GREEN = "#dff4e5"
    ORANGE = "#fff0d8"
    RED = "#ffe1e1"
    DARK = "#243447"

    def __init__(self, root):
        self.root = root
        root.title("СМО — кухня фастфуд-ресторана | Вариант 20")
        root.geometry("1280x820")
        root.minsize(980, 680)
        root.configure(bg=self.BG)
        self.running = False
        self.engine = None
        self.step_delay = tk.IntVar(value=250)
        self._build()
        self.reset_model()



    def _build(self):
        header = tk.Frame(self.root, bg=self.DARK, padx=12, pady=8)
        header.pack(fill="x")
        tk.Label(header, text="КУХНЯ ФАСТФУД-РЕСТОРАНА · СМО ВАРИАНТ 20", bg=self.DARK, fg="white", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(header, text="ОД2 — шаги и состояние системы   |   ОР1 — автоматический прогон", bg=self.DARK, fg="#cbd8e5", font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))

        body = tk.Frame(self.root, bg=self.BG)
        body.pack(fill="both", expand=True, padx=8, pady=8)
        settings = tk.Frame(body, bg="white", relief="groove", bd=1, padx=9, pady=8, width=205)
        settings.pack(side="left", fill="y")
        settings.pack_propagate(False)
        tk.Label(settings, text="ПАРАМЕТРЫ", bg="white", fg=self.DARK, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        self.vars = {}
        fields = [("cooks", "Повара", "4"), ("buffer", "Тикет-лента", "5"), ("duration", "Модельное время", "1000"), ("mean_service", "Среднее приготовление", "5.0"), ("arrival_min", "Интервал поступления: от", "1.0"), ("arrival_max", "Интервал поступления: до", "3.0")]
        for key, label, default in fields:
            tk.Label(settings, text=label, bg="white", fg="#344054", anchor="w", font=("Segoe UI", 8, "bold")).pack(fill="x", pady=(5, 1))
            var = tk.StringVar(value=default); self.vars[key] = var
            ttk.Entry(settings, textvariable=var).pack(fill="x")

        ttk.Separator(settings).pack(fill="x", pady=7)
        self.speed_label = tk.Label(settings, text="Скорость: 250 мс/шаг (4.0 шага/с)", bg="white", fg="#344054", font=("Segoe UI", 8, "bold"))
        self.speed_label.pack(anchor="w")
        ttk.Scale(settings, from_=0, to=1000, variable=self.step_delay, orient="horizontal", command=self._speed_changed).pack(fill="x", pady=(2, 0))
        tk.Label(settings, text="0 мс — максимально быстро", bg="white", fg="#667085", font=("Segoe UI", 8)).pack(anchor="w")
        ttk.Separator(settings).pack(fill="x", pady=7)
        self.btn_step = ttk.Button(settings, text="Следующий шаг ОД2", command=self.step_once); self.btn_step.pack(fill="x", pady=2)
        self.btn_auto = ttk.Button(settings, text="Запустить ОР1", command=self.start_auto); self.btn_auto.pack(fill="x", pady=2)
        self.btn_stop = ttk.Button(settings, text="Остановить", command=self.stop_auto, state="disabled"); self.btn_stop.pack(fill="x", pady=2)
        ttk.Button(settings, text="Сброс / новая модель", command=self.reset_model).pack(fill="x", pady=(6, 2))
        ttk.Button(settings, text="Показать ОР1", command=self.show_results).pack(fill="x", pady=2)
        tk.Label(settings, text="ОД2 — вручную по событиям. ОР1 — автоматический прогон с текущими параметрами.", bg="white", fg="#667085", wraplength=175, justify="left", font=("Segoe UI", 8)).pack(anchor="w", pady=(8, 0))

        right = tk.Frame(body, bg=self.BG); right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        scheme_frame = tk.LabelFrame(right, text="ОД2 · Схема текущего состояния", bg="white", padx=4, pady=4)
        scheme_frame.pack(fill="x")
        self.canvas = tk.Canvas(scheme_frame, bg="white", height=345, highlightthickness=0)
        self.canvas.pack(fill="x", expand=True)
        self.status = tk.Label(right, text="", bg=self.BG, fg=self.DARK, font=("Segoe UI", 9, "bold"), anchor="w")
        self.status.pack(fill="x", pady=(4, 3))
        lower = ttk.Panedwindow(right, orient="horizontal"); lower.pack(fill="both", expand=True)
        log_frame = tk.LabelFrame(lower, text="Текст шага", padx=4, pady=4)
        self.log = tk.Text(log_frame, height=10, wrap="word", font=("Consolas", 9), bg="#101820", fg="#d7e3ee", insertbackground="white", relief="flat")
        log_scroll = ttk.Scrollbar(log_frame, command=self.log.yview); self.log.configure(yscrollcommand=log_scroll.set)
        log_scroll.pack(side="right", fill="y"); self.log.pack(side="left", fill="both", expand=True)
        lower.add(log_frame, weight=3)
        result_frame = tk.LabelFrame(lower, text="ОР1 · Итоги", padx=4, pady=4)
        self.results = ttk.Treeview(result_frame, columns=("metric", "value"), show="headings", height=10)
        self.results.heading("metric", text="Показатель"); self.results.heading("value", text="Значение")
        self.results.column("metric", width=205, anchor="w"); self.results.column("value", width=105, anchor="center")
        res_scroll = ttk.Scrollbar(result_frame, command=self.results.yview); self.results.configure(yscrollcommand=res_scroll.set)
        res_scroll.pack(side="right", fill="y"); self.results.pack(side="left", fill="both", expand=True)
        lower.add(result_frame, weight=2)

        self.canvas.bind("<Configure>", lambda _e: self._draw_scheme())



    def _speed_changed(self, _value=None):
        ms = int(self.step_delay.get())
        rate = "∞" if ms == 0 else f"{1000/ms:.1f}"
        self.speed_label.config(text=f"Скорость: {ms} мс/шаг ({rate} шага/с)")



    def _read_config(self):
        try:
            cfg = {k: v.get().strip() for k, v in self.vars.items()}
            cooks, capacity = int(cfg["cooks"]), int(cfg["buffer"])
            duration, mean = float(cfg["duration"]), float(cfg["mean_service"])
            amin, amax = float(cfg["arrival_min"]), float(cfg["arrival_max"])
            if cooks < 1 or capacity < 1 or duration <= 0 or mean <= 0 or amin < 0 or amax <= amin:
                raise ValueError("Повара/буфер >= 1; длительность/среднее обслуживание > 0; arrival-max > arrival-min >= 0.")
            return cooks, capacity, mean, amin, amax, duration
        except Exception as exc:
            messagebox.showerror("Некорректные параметры", str(exc)); return None



    def reset_model(self):
        self.stop_auto()
        config = self._read_config()
        if not config: return
        self.engine = SimulationEngine(*config)
        self.log.delete("1.0", "end")
        for item in self.results.get_children(): self.results.delete(item)
        self._refresh("Модель готова.")
        self._append_log(f"Модель создана | поваров: {config[0]} | лента: {config[1]} | длительность: {config[5]:g}")

    def _append_log(self, text):
        self.log.insert("end", text + "\n")
        # Keep recent steps only to avoid an oversized, slow terminal-like pane.
        line_count = int(self.log.index("end-1c").split(".")[0])
        if line_count > 500:
            self.log.delete("1.0", f"{line_count-350}.0")
        self.log.see("end")

    def _terminal_snapshot(self):
        e = self.engine
        belt = " → ".join(f"#{o.order_id}/И{o.source_id}" for o in e.buffer.snapshot()) or "пусто"
        cooks = ", ".join(f"П{c.cook_id}: свободен" if c.is_free() else f"П{c.cook_id}=#{c.current.order_id}" for c in e.cooks)
        total = sum(e.stats.generated); reject_pct = e.stats.rejected/total*100 if total else 0
        return (f"ОД2 шаг {e.step_number} | t={e.now:.3f} | {e.last_action}\n"
                f"Источники: {e.stats.generated[0]}/{e.stats.generated[1]}/{e.stats.generated[2]} | лента {e.buffer.size()}/{e.buffer.capacity}: {belt}\n"
                f"Повара: {cooks} | указатель П{e.expeditor.ring_pointer+1}\n"
                f"Поступило {total} · готово {e.stats.served} · отказ {e.stats.rejected} ({reject_pct:.1f}%)")

    def step_once(self):
        if self.running or not self.engine: return
        if not self.engine.step():
            self._refresh("Моделирование завершено."); self.show_results(); return
        self._refresh(self.engine.last_action); self._append_log(self._terminal_snapshot())

    def _refresh(self, action):
        self.status.config(text=f"Шаг {self.engine.step_number} · t={self.engine.now:.2f} · {action}")
        self._draw_scheme(); self._update_results()

    def _draw_scheme(self):
        e, c = self.engine, self.canvas
        c.delete("all")
        w = max(c.winfo_width(), 760); h = 345
        c.config(scrollregion=(0, 0, w, h))
        def box(x, y, ww, hh, title, detail="", fill="#ffffff", outline="#526273", fs=9):
            c.create_rectangle(x, y, x+ww, y+hh, fill=fill, outline=outline, width=1.5)
            c.create_text(x+ww/2, y+17, text=title, font=("Segoe UI", fs, "bold"), fill=self.DARK, width=ww-8)
            if detail: c.create_text(x+ww/2, y+hh/2+9, text=detail, font=("Consolas", 8), fill=self.DARK, justify="center", width=ww-8)
        def arrow(x1,y1,x2,y2): c.create_line(x1,y1,x2,y2,arrow="last",width=1.5,fill="#526273")
        # compact horizontal flow
        sx, sw, sh = 12, 138, 48
        sources = ["И1 · Касса", "И2 · Приложение", "И3 · Агрегаторы"]
        for i, label in enumerate(sources):
            yy = 44+i*58
            box(sx, yy, sw, sh, label, f"Заказов: {e.stats.generated[i]}\nДалее: {e.source_next.get(i+1, 0):.2f}", self.BLUE, fs=8)
        intake_x, intake_w = 178, 116
        box(intake_x, 112, intake_w, 92, "ДП · Приём", "Свободный повар?\nДа → напрямую", self.ORANGE)
        # Buffer compact slots, capped visually
        bx, by, bw, bh = 322, 86, 250, 132
        box(bx, by, bw, bh, f"БП · Тикет-лента {e.buffer.size()}/{e.buffer.capacity}", "", self.BLUE)
        orders = e.buffer.snapshot(); slot_max = min(max(e.buffer.capacity, 1), 8)
        for idx in range(slot_max):
            x = bx+8+idx*29
            if x+25 > bx+bw-6: break
            if idx < len(orders):
                o=orders[idx]; fill="#f8c98b" if idx==0 else "#c8dcf5"; txt=f"#{o.order_id}\nИ{o.source_id}"
            else: fill="#f3f6f9"; txt="—"
            c.create_rectangle(x, by+48, x+24, by+96, fill=fill, outline="#8293a5")
            c.create_text(x+12, by+72, text=txt, font=("Consolas", 7), fill=self.DARK)
        if e.buffer.capacity > slot_max: c.create_text(bx+bw-18, by+114, text=f"+{e.buffer.capacity-slot_max}", font=("Segoe UI", 8), fill=self.DARK)
        expx, expw = 594, 115
        box(expx, 112, expw, 92, "ДВ · Экспедитор", "FIFO + кольцевой\nвыбор повара", self.ORANGE)
        arrow(sx+sw, 68, intake_x, 132); arrow(sx+sw, 126, intake_x, 155); arrow(sx+sw, 184, intake_x, 180)
        arrow(intake_x+intake_w, 154, bx, 154); arrow(bx+bw, 154, expx, 154)
        # direct-to-cook path shown as dashed connector below buffer
        c.create_line(intake_x+intake_w/2, 205, intake_x+intake_w/2, 232, 450, 232, 450, 252, arrow="last", dash=(3,3), fill="#526273")
        c.create_text(370, 238, text="назначение свободному повару", font=("Segoe UI", 7), fill="#526273")
        cook_start, cook_y, cw, ch, gap = 25, 250, 112, 45, 10
        max_cols=max(1, min(6, (w-40)//(cw+gap)))
        for idx, cook in enumerate(e.cooks):
            row, col = divmod(idx, max_cols); x=cook_start+col*(cw+gap); y=cook_y+row*(ch+7)
            fill=self.GREEN if cook.is_free() else self.RED
            detail="Свободен" if cook.is_free() else f"#{cook.current.order_id} · И{cook.current.source_id}"
            box(x,y,cw,ch,f"П{cook.cook_id}",detail,fill,fs=8)
        rows=(len(e.cooks)+max_cols-1)//max_cols
        cook_bottom=cook_y+rows*(ch+7)
        summary_y=max(340,cook_bottom+5)
        total=sum(e.stats.generated); pct=e.stats.rejected/total*100 if total else 0
        c.create_text(10, summary_y, text=f"Готово {e.stats.served}  ·  Отказы {e.stats.rejected} ({pct:.1f}%)  ·  В системе {e.buffer.size()+sum(not cook.is_free() for cook in e.cooks)}", anchor="w", font=("Segoe UI", 8, "bold"), fill=self.DARK)
        c.create_text(w-10, summary_y, text=f"Указатель П{e.expeditor.ring_pointer+1}", anchor="e", font=("Segoe UI", 8), fill=self.DARK)
        c.config(height=max(360, summary_y+18))

    def _update_results(self):
        for item in self.results.get_children(): self.results.delete(item)
        for metric, value in self.engine.results(): self.results.insert("", "end", values=(metric, value))

    def show_results(self):
        if not self.engine: return
        self._update_results()
        self._append_log("ОР1 · результаты: " + " | ".join(f"{k}: {v}" for k,v in self.engine.results()))

    def start_auto(self):
        if not self.engine or self.running: return
        self.running=True; self.btn_auto.config(state="disabled"); self.btn_step.config(state="disabled"); self.btn_stop.config(state="normal")
        self._auto_tick()

    def _auto_tick(self):
        if not self.running: return
        if not self.engine.step():
            self.running=False; self.btn_auto.config(state="normal"); self.btn_step.config(state="normal"); self.btn_stop.config(state="disabled")
            self._refresh("ОР1 завершён."); self.show_results(); return
        self._refresh(self.engine.last_action); self._append_log(self._terminal_snapshot())
        delay=int(self.step_delay.get())
        self.root.after(max(1, delay), self._auto_tick)

    def stop_auto(self):
        self.running=False
        if hasattr(self, "btn_auto"):
            self.btn_auto.config(state="normal"); self.btn_step.config(state="normal"); self.btn_stop.config(state="disabled")


def main():
    root=tk.Tk()
    try: ttk.Style().theme_use("clam")
    except tk.TclError: pass
    KitchenGUI(root); root.mainloop()

if __name__ == "__main__": main()
