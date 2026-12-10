"""
Окно 3: Журнал операций.

Содержит таблицу всех операций, фильтры по валюте и периоду,
график накопительной суммы и кнопку экспорта в CSV.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

if TYPE_CHECKING:
    from .controller import AppController


class OperationLogFrame(ttk.Frame):
    """Фрейм для просмотра и экспорта журнала операций."""

    def __init__(self, parent: tk.Widget, controller: "AppController"):
        super().__init__(parent)
        self.controller = controller
        
        self._create_widgets()
        # При инициализации сразу загружаем данные (все операции)
        self._refresh_data()

    def _create_widgets(self):
        # --- Панель фильтров ---
        filter_frame = ttk.LabelFrame(self, text="Фильтры", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        # Фильтр по валюте
        ttk.Label(filter_frame, text="Валюта:").grid(row=0, column=0, padx=5)
        self.filter_currency_var = tk.StringVar(value="Все")
        self.filter_currency_combo = ttk.Combobox(
            filter_frame, textvariable=self.filter_currency_var, state="readonly", width=10
        )
        self.filter_currency_combo.grid(row=0, column=1, padx=5)

        # Фильтр по периоду
        ttk.Label(filter_frame, text="Период:").grid(row=0, column=2, padx=5)
        self.filter_period_var = tk.StringVar(value="Все время")
        periods = ["Все время", "Последние 30 дней", "Последние 90 дней"]
        self.filter_period_combo = ttk.Combobox(
            filter_frame, textvariable=self.filter_period_var, values=periods, state="readonly", width=20
        )
        self.filter_period_combo.grid(row=0, column=3, padx=5)

        # Кнопка применения фильтра
        self.apply_btn = ttk.Button(filter_frame, text="Применить фильтр", command=self._refresh_data)
        self.apply_btn.grid(row=0, column=4, padx=15)

        # Кнопка экспорта
        self.export_btn = ttk.Button(filter_frame, text="Экспорт в CSV", command=self._on_export)
        self.export_btn.grid(row=0, column=5, padx=5)

        # --- Панель с таблицей и графиком (делим на две части) ---
        content_frame = ttk.Frame(self)
        content_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Левая часть (Таблица)
        table_frame = ttk.LabelFrame(content_frame, text="История операций", padding=5)
        table_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        columns = ("date", "amount", "from", "to", "rate", "result", "comment")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        # Настройка заголовков и ширины колонок
        headers = [
            ("date", "Дата", 120), ("amount", "Сумма", 70), 
            ("from", "Из", 50), ("to", "В", 50), 
            ("rate", "Курс", 70), ("result", "Результат", 80), ("comment", "Комментарий", 100)
        ]
        for col, text, width in headers:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center")
            
        # Скроллбар для таблицы
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Правая часть (График накопительной суммы)
        chart_frame = ttk.LabelFrame(content_frame, text="Накопительная сумма конвертаций", padding=5)
        chart_frame.pack(side="right", fill="both", expand=True, padx=(5, 0))
        
        self.fig = Figure(figsize=(4, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def _refresh_data(self):
        """Загружает отфильтрованные данные из репозитория и обновляет таблицу и график."""
        # Собираем данные фильтра
        currency = self.filter_currency_var.get()
        if currency == "Все":
            currency = None
            
        period_str = self.filter_period_var.get()
        days = None
        if period_str == "Последние 30 дней":
            days = 30
        elif period_str == "Последние 90 дней":
            days = 90

        # Получаем данные
        records = self.controller.get_operations(currency=currency, days=days)
        
        # Обновляем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for r in reversed(records): # reversed, чтобы новые были сверху
            self.tree.insert("", "end", values=(
                r.date, r.amount, r.from_currency, r.to_currency, r.rate, r.result, r.comment
            ))

        # Обновляем выпадающий список валют (собираем уникальные из всех записей)
        self._update_currency_filter()
        
        # Обновляем график
        self._update_chart(records)

    def _update_currency_filter(self):
        """Обновляет список доступных валют в фильтре на основе всех записей."""
        all_records = self.controller.get_operations()
        currencies = set()
        for r in all_records:
            currencies.add(r.from_currency)
            currencies.add(r.to_currency)
        
        values = ["Все"] + sorted(list(currencies))
        self.filter_currency_combo['values'] = values
        if self.filter_currency_var.get() not in values:
            self.filter_currency_var.set("Все")

    def _update_chart(self, records):
        """Строит график накопительной суммы."""
        self.ax.clear()
        
        if not records:
            self.ax.text(0.5, 0.5, "Нет данных для отображения", 
                         horizontalalignment='center', verticalalignment='center', transform=self.ax.transAxes)
            self.canvas.draw()
            return

        # Считаем накопительную сумму (cumulative sum)
        dates = [r.date for r in records]
        results = [r.result for r in records]
        
        cumulative = []
        current_sum = 0.0
        for res in results:
            current_sum += res
            cumulative.append(current_sum)

        # Рисуем
        self.ax.plot(dates, cumulative, marker='o', linestyle='-', color='purple', linewidth=2)
        self.ax.fill_between(range(len(dates)), cumulative, alpha=0.2, color='purple')
        
        self.ax.set_title("Накопительная сумма")
        self.ax.set_ylabel("Сумма")
        # Разрежаем подписи по оси X
        self.ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=5))
        self.ax.grid(True, linestyle="--", alpha=0.6)
        
        # Поворачиваем подписи дат по X, чтобы они не налезали друг на друга
        for label in self.ax.get_xticklabels():
            label.set_rotation(30)
            label.set_horizontalalignment('right')
            
        self.fig.tight_layout()
        self.canvas.draw()

    def _on_export(self):
        """Обработчик кнопки экспорта в CSV."""
        # Открываем диалоговое окно сохранения файла
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV файлы", "*.csv"), ("Все файлы", "*.*")],
            title="Сохранить журнал операций",
            initialfile="operations_export.csv"
        )
        
        if not filepath:
            return # Пользователь отменил выбор

        success, msg = self.controller.export_csv(Path(filepath))
        
        if success:
            messagebox.showinfo("Успех", msg)
        else:
            messagebox.showerror("Ошибка", msg)