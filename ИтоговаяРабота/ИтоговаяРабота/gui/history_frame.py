"""
Окно 2: История курса.

Позволяет выбрать пару валют и период, строит два графика
(линейный график курса и изменение в процентах) и показывает статистику.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

import matplotlib
matplotlib.use("TkAgg") # Важно для встраивания в tkinter
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

if TYPE_CHECKING:
    from .controller import AppController
    from src.models import RateHistory


class RateHistoryFrame(ttk.Frame):
    """Фрейм для просмотра истории курса."""

    def __init__(self, parent: tk.Widget, controller: "AppController"):
        super().__init__(parent)
        self.controller = controller
        self.currencies = [] # Список кодов валют
        
        self._create_widgets()
        self._load_currencies()

    def _create_widgets(self):
        # --- Панель управления ---
        control_frame = ttk.LabelFrame(self, text="Параметры графика", padding=10)
        control_frame.pack(fill="x", padx=10, pady=5)

        # Выбор валют
        ttk.Label(control_frame, text="Валюта 1:").grid(row=0, column=0, padx=5)
        self.base_var = tk.StringVar()
        self.base_combo = ttk.Combobox(control_frame, textvariable=self.base_var, state="readonly", width=10)
        self.base_combo.grid(row=0, column=1, padx=5)

        ttk.Label(control_frame, text="Валюта 2:").grid(row=0, column=2, padx=5)
        self.quote_var = tk.StringVar()
        self.quote_combo = ttk.Combobox(control_frame, textvariable=self.quote_var, state="readonly", width=10)
        self.quote_combo.grid(row=0, column=3, padx=5)

        # Выбор периода
        ttk.Label(control_frame, text="Период:").grid(row=1, column=0, padx=5, pady=10)
        self.period_var = tk.StringVar(value="30")
        periods = [("30 дней", "30"), ("90 дней", "90"), ("365 дней", "365")]
        for text, val in periods:
            ttk.Radiobutton(
                control_frame, text=text, value=val, variable=self.period_var
            ).grid(row=1, column=int(val)//30 if val != "365" else 3, padx=5, pady=10)
            # Примечание: хитрое расположение радиокнопок, чтобы не прыгали
        # Выровняем радиокнопки:
        # (очистим и расставим заново, если они прыгнули)
        for widget in control_frame.grid_slaves(row=1):
            if isinstance(widget, ttk.Radiobutton):
                widget.destroy()
        
        # Расставляем радиокнопки ровно
        ttk.Radiobutton(control_frame, text="30 дней", value="30", variable=self.period_var).grid(row=1, column=1, padx=5)
        ttk.Radiobutton(control_frame, text="90 дней", value="90", variable=self.period_var).grid(row=1, column=2, padx=5)
        ttk.Radiobutton(control_frame, text="365 дней", value="365", variable=self.period_var).grid(row=1, column=3, padx=5)

        # Кнопка построения
        self.build_btn = ttk.Button(control_frame, text="Построить графики", command=self._on_build)
        self.build_btn.grid(row=0, column=4, rowspan=2, padx=20)

        # --- Панель статистики ---
        stats_frame = ttk.LabelFrame(self, text="Статистика", padding=10)
        stats_frame.pack(fill="x", padx=10, pady=5)
        
        self.stats_labels = {}
        labels = [("min", "Минимум:"), ("max", "Максимум:"), ("avg", "Среднее:"), ("vol", "Волатильность:")]
        for i, (key, text) in enumerate(labels):
            ttk.Label(stats_frame, text=text).grid(row=0, column=i*2, padx=5, sticky="e")
            lbl = ttk.Label(stats_frame, text="-", font=("Segoe UI", 10, "bold"))
            lbl.grid(row=0, column=i*2+1, padx=5, sticky="w")
            self.stats_labels[key] = lbl

        # --- Область графиков (вкладки) ---
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)

        # Вкладка 1: Линейный график
        self.tab1 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab1, text="Курс")
        self.fig1 = Figure(figsize=(5, 3), dpi=100)
        self.ax1 = self.fig1.add_subplot(111)
        self.canvas1 = FigureCanvasTkAgg(self.fig1, master=self.tab1)
        self.canvas1.get_tk_widget().pack(fill="both", expand=True)

        # Вкладка 2: Изменение в процентах
        self.tab2 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab2, text="Изменение (%)")
        self.fig2 = Figure(figsize=(5, 3), dpi=100)
        self.ax2 = self.fig2.add_subplot(111)
        self.canvas2 = FigureCanvasTkAgg(self.fig2, master=self.tab2)
        self.canvas2.get_tk_widget().pack(fill="both", expand=True)

    def _load_currencies(self):
        """Загружает список валют (тот же метод контроллера, что и в конвертере)."""
        currencies_dict = self.controller.get_currencies()
        self.currencies = sorted(currencies_dict.keys())
        
        self.base_combo['values'] = self.currencies
        self.quote_combo['values'] = self.currencies
        
        if "USD" in self.currencies:
            self.base_var.set("USD")
        if "EUR" in self.currencies:
            self.quote_var.set("EUR")

    def _on_build(self):
        """Обработчик кнопки построения графиков."""
        base = self.base_var.get()
        quote = self.quote_var.get()
        period = int(self.period_var.get())

        if not base or not quote:
            messagebox.showwarning("Внимание", "Выберите валюты.")
            return
        if base == quote:
            messagebox.showwarning("Внимание", "Выберите разные валюты.")
            return

        self.build_btn.config(state="disabled", text="Загрузка...")
        self.update_idletasks()

        success, data = self.controller.get_rate_history(base, quote, period)
        
        self.build_btn.config(state="normal", text="Построить графики")

        if not success:
            messagebox.showerror("Ошибка", str(data))
            return

        self._update_charts_and_stats(data)

    def _update_charts_and_stats(self, history: "RateHistory"):
        """Обновляет графики и статистику на основе полученных данных."""
        # 1. Обновление статистики
        stats = self.controller.get_statistics(history)
        
        self.stats_labels["min"].config(text=f"{stats['min']:.4f}")
        self.stats_labels["max"].config(text=f"{stats['max']:.4f}")
        self.stats_labels["avg"].config(text=f"{stats['avg']:.4f}")
        self.stats_labels["vol"].config(text=f"{stats['volatility']:.4f}")

        # Подготовка данных для графиков
        dates = [p.date for p in history.points]
        rates = [p.rate for p in history.points]
        
        # Расчёт изменения в процентах относительно первого дня
        if rates:
            base_rate = rates[0]
            if base_rate != 0:
                percent_changes = [((r - base_rate) / base_rate) * 100 for r in rates]
            else:
                percent_changes = [0.0 for _ in rates]
        else:
            percent_changes = []

        # 2. Отрисовка Графика 1 (Курс)
        self.ax1.clear()
        self.ax1.plot(dates, rates, marker='o', linestyle='-', color='b', linewidth=2, markersize=4)
        self.ax1.set_title(f"Курс {history.base}/{history.quote}")
        self.ax1.set_ylabel("Курс")
        # Разрежаем подписи по оси X (чтобы не было каши)
        self.ax1.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=8))
        self.ax1.grid(True, linestyle="--", alpha=0.6)
        self.fig1.tight_layout()
        self.canvas1.draw()

        # 3. Отрисовка Графика 2 (Изменение в %)
        self.ax2.clear()
        self.ax2.plot(dates, percent_changes, marker='o', linestyle='-', color='g', linewidth=2, markersize=4)
        self.ax2.axhline(y=0, color='r', linestyle='--', alpha=0.5) # Нулевая линия
        self.ax2.set_title(f"Изменение {history.base}/{history.quote} в %")
        self.ax2.set_ylabel("Изменение (%)")
        self.ax2.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=8))
        self.ax2.grid(True, linestyle="--", alpha=0.6)
        self.fig2.tight_layout()
        self.canvas2.draw()