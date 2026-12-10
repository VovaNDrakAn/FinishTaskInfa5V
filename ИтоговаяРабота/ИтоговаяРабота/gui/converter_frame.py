"""
Окно 1: Конвертер валют.

Содержит поля ввода, Combobox для выбора валют, кнопку конвертации,
блок результата и историю последних 10 конвертаций.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .controller import AppController


class ConverterFrame(ttk.Frame):
    """Фрейм для конвертации валют."""

    def __init__(self, parent: tk.Widget, controller: "AppController"):
        super().__init__(parent)
        self.controller = controller
        
        # Список для хранения последних 10 конвертаций (только для отображения)
        self.recent_conversions = []
        
        self._create_widgets()
        self._load_currencies()

    def _create_widgets(self):
        # --- Блок ввода ---
        input_frame = ttk.LabelFrame(self, text="Параметры конвертации", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Сумма (с валидацией ввода)
        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, sticky="w", pady=5)
        
        # Регистрируем функцию валидации
        vcmd = (self.register(self._validate_amount), '%P')
        self.amount_var = tk.StringVar(value="1.0")
        self.amount_entry = ttk.Entry(
            input_frame, 
            textvariable=self.amount_var, 
            validate="key", 
            validatecommand=vcmd,
            width=20
        )
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        # Валюта-источник
        ttk.Label(input_frame, text="Из валюты:").grid(row=1, column=0, sticky="w", pady=5)
        self.from_currency_var = tk.StringVar()
        self.from_currency_combo = ttk.Combobox(
            input_frame, textvariable=self.from_currency_var, state="readonly", width=17
        )
        self.from_currency_combo.grid(row=1, column=1, padx=5, pady=5)

        # Валюта-назначение
        ttk.Label(input_frame, text="В валюту:").grid(row=2, column=0, sticky="w", pady=5)
        self.to_currency_var = tk.StringVar()
        self.to_currency_combo = ttk.Combobox(
            input_frame, textvariable=self.to_currency_var, state="readonly", width=17
        )
        self.to_currency_combo.grid(row=2, column=1, padx=5, pady=5)
        
        # Кнопка смены валют (творческая фича "Обратная конвертация")
        self.swap_btn = ttk.Button(input_frame, text="⇄", width=3, command=self._swap_currencies)
        self.swap_btn.grid(row=1, column=2, rowspan=2, padx=10)

        # Комментарий (для журнала операций)
        ttk.Label(input_frame, text="Комментарий:").grid(row=3, column=0, sticky="w", pady=5)
        self.comment_var = tk.StringVar()
        self.comment_entry = ttk.Entry(input_frame, textvariable=self.comment_var, width=23)
        self.comment_entry.grid(row=3, column=1, padx=5, pady=5)

        # Кнопка конвертации
        self.convert_btn = ttk.Button(self, text="Конвертировать", command=self._on_convert)
        self.convert_btn.pack(pady=10)

        # --- Блок результата ---
        self.result_frame = ttk.LabelFrame(self, text="Результат", padding=10)
        self.result_frame.pack(fill="x", padx=10, pady=5)
        
        self.result_label = ttk.Label(
            self.result_frame, 
            text="Введите сумму и нажмите «Конвертировать»", 
            font=("Segoe UI", 12, "bold")
        )
        self.result_label.pack()
        
        self.rate_label = ttk.Label(self.result_frame, text="")
        self.rate_label.pack(pady=2)
        
        self.time_label = ttk.Label(self.result_frame, text="", foreground="gray")
        self.time_label.pack()

        # --- История последних 10 конвертаций ---
        history_frame = ttk.LabelFrame(self, text="Последние 10 конвертаций", padding=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Используем Treeview для красивой таблицы
        columns = ("amount", "from", "to", "result")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=5)
        
        self.history_tree.heading("amount", text="Сумма")
        self.history_tree.heading("from", text="Из")
        self.history_tree.heading("to", text="В")
        self.history_tree.heading("result", text="Результат")
        
        self.history_tree.column("amount", width=80)
        self.history_tree.column("from", width=50, anchor="center")
        self.history_tree.column("to", width=50, anchor="center")
        self.history_tree.column("result", width=100)
        
        self.history_tree.pack(fill="both", expand=True)

    def _validate_amount(self, proposed_value: str) -> bool:
        """
        Валидация ввода суммы.
        Разрешает только цифры, одну точку или запятую, и минус (для защиты).
        Пустая строка разрешена (чтобы можно было всё стереть).
        """
        if not proposed_value:
            return True
        
        # Заменяем запятую на точку для единообразия проверки
        test_value = proposed_value.replace(",", ".")
        
        # Разрешаем только одну точку
        if test_value.count(".") > 1:
            return False
            
        # Проверяем, что состоит из цифр и (опционально) одной точки
        parts = test_value.split(".")
        for part in parts:
            if part and not part.isdigit():
                return False
                
        return True

    def _load_currencies(self):
        """Загружает список валют через контроллер (с учетом fallback)."""
        # Временная блокировка кнопки на время загрузки
        self.convert_btn.config(state="disabled", text="Загрузка валют...")
        self.update_idletasks() # Принудительно обновляем интерфейс
        
        currencies = self.controller.get_currencies()
        
        # Сортируем ключи для удобства (USD, EUR, RUB и т.д.)
        currency_codes = sorted(currencies.keys())
        
        self.from_currency_combo['values'] = currency_codes
        self.to_currency_combo['values'] = currency_codes
        
        # Устанавливаем значения по умолчанию
        if "USD" in currency_codes:
            self.from_currency_var.set("USD")
        if "EUR" in currency_codes:
            self.to_currency_var.set("EUR")
            
        self.convert_btn.config(state="normal", text="Конвертировать")

    def _swap_currencies(self):
        """Меняет валюты местами (творческая фича)."""
        from_val = self.from_currency_var.get()
        to_val = self.to_currency_var.get()
        self.from_currency_var.set(to_val)
        self.to_currency_var.set(from_val)

    def _on_convert(self):
        """Обработчик нажатия на кнопку конвертации."""
        amount = self.amount_var.get()
        from_cur = self.from_currency_var.get()
        to_cur = self.to_currency_var.get()
        comment = self.comment_var.get()

        if not amount or not from_cur or not to_cur:
            messagebox.showwarning("Внимание", "Заполните все поля.")
            return

        if from_cur == to_cur:
            messagebox.showwarning("Внимание", "Выберите разные валюты.")
            return

        # Показываем, что идет загрузка (чтобы пользователь не думал, что программа зависла)
        self.convert_btn.config(state="disabled", text="Конвертация...")
        self.update_idletasks()

        # Вызов контроллера
        success, data = self.controller.convert(amount, from_cur, to_cur, comment)
        
        self.convert_btn.config(state="normal", text="Конвертировать")

        if not success:
            messagebox.showerror("Ошибка", str(data))
            return

        # Обновляем UI
        self.result_label.config(
            text=f"{data.amount} {data.from_currency} = {data.converted_amount} {data.to_currency}"
        )
        self.rate_label.config(text=f"Курс: 1 {data.from_currency} = {data.rate} {data.to_currency}")
        self.time_label.config(text=f"Обновлено: {data.timestamp.strftime('%d.%m.%Y %H:%M:%S')}")

        # Добавляем в историю (и оставляем только 10 последних)
        self.recent_conversions.insert(0, data) # Вставляем в начало
        if len(self.recent_conversions) > 10:
            self.recent_conversions.pop() # Удаляем самый старый

        self._update_history_tree()

    def _update_history_tree(self):
        """Перерисовывает таблицу последних конвертаций."""
        # Очищаем текущие записи
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
            
        for conv in self.recent_conversions:
            self.history_tree.insert("", "end", values=(
                conv.amount,
                conv.from_currency,
                conv.to_currency,
                conv.converted_amount
            ))