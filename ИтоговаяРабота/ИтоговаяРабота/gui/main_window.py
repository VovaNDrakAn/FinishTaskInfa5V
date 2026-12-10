"""
Главное окно приложения.

Реализует один Tk root с переключением между тремя фреймами (экранами),
содержит верхнюю панель навигации, меню и горячие клавиши.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

# Импортируем наши фреймы
from .converter_frame import ConverterFrame
from .history_frame import RateHistoryFrame
from .log_frame import OperationLogFrame

if TYPE_CHECKING:
    from .controller import AppController


class MainWindow(tk.Tk):
    """Главное окно приложения (корневое)."""

    def __init__(self, controller: "AppController"):
        super().__init__()
        self.controller = controller
        
        self.title("Курсовой Конвертер — валюты и история")
        self.geometry("1100x700")
        self.minsize(900, 600)

        self._setup_styles()
        self._create_menu()
        self._create_top_nav()
        self._create_frames()
        self._bind_hotkeys()

        # По умолчанию открываем окно Конвертера
        self.show_frame("converter")

    def _setup_styles(self):
        """Настройка стилей ttk (опционально, но делает интерфейс опрятнее)."""
        style = ttk.Style()
        # Используем более современную тему, если доступна
        if "clam" in style.theme_names():
            style.theme_use("clam")
        
        # Настраиваем шрифты для навигации
        style.configure("Nav.TButton", font=("Segoe UI", 10, "bold"), padding=10)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _create_menu(self):
        """Создаёт верхнее меню приложения."""
        menubar = tk.Menu(self)

        # Меню "Файл"
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Экспорт в CSV (Ctrl+S)", command=self._quick_export)
        file_menu.add_separator()
        file_menu.add_command(label="Выход (Ctrl+Q)", command=self.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)

        # Меню "Вид"
        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="Конвертер", command=lambda: self.show_frame("converter"))
        view_menu.add_command(label="История курса", command=lambda: self.show_frame("history"))
        view_menu.add_command(label="Журнал операций", command=lambda: self.show_frame("log"))
        menubar.add_cascade(label="Вид", menu=view_menu)

        # Меню "Справка"
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self._show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.config(menu=menubar)

    def _create_top_nav(self):
        """Создаёт верхнюю панель с кнопками переключения окон."""
        nav_frame = ttk.Frame(self, padding=5)
        nav_frame.pack(side="top", fill="x")

        self.nav_buttons = {}
        buttons = [
            ("converter", "1. Конвертер"),
            ("history", "2. История курса"),
            ("log", "3. Журнал операций"),
        ]

        for key, text in buttons:
            btn = ttk.Button(
                nav_frame, 
                text=text, 
                style="Nav.TButton",
                command=lambda k=key: self.show_frame(k)
            )
            btn.pack(side="left", padx=5, pady=5)
            self.nav_buttons[key] = btn

        # Кнопка обновления (F5)
        refresh_btn = ttk.Button(
            nav_frame, text="🔄 Обновить (F5)", command=self._refresh_current
        )
        refresh_btn.pack(side="right", padx=5, pady=5)

    def _create_frames(self):
        """Создаёт контейнер и инициализирует все 3 фрейма."""
        self.container = ttk.Frame(self)
        self.container.pack(side="bottom", fill="both", expand=True)

        # Создаём фреймы
        self.frames = {}
        self.frames["converter"] = ConverterFrame(self.container, self.controller)
        self.frames["history"] = RateHistoryFrame(self.container, self.controller)
        self.frames["log"] = OperationLogFrame(self.container, self.controller)

        # Размещаем их в одном и том же месте (друг на друге)
        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

        # Настраиваем сетку контейнера, чтобы фреймы растягивались
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

    def show_frame(self, name: str):
        """Поднимает нужный фрейм на передний план."""
        if name not in self.frames:
            return
        
        # Поднимаем нужный фрейм
        self.frames[name].tkraise()
        
        # Обновляем выделение активной кнопки (опционально)
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.state(["pressed", "active"])
            else:
                btn.state(["!pressed"])
                
        # Если переходим в журнал, обновляем там данные (чтобы были видны свежие операции)
        if name == "log":
            self.frames["log"]._refresh_data()

    def _bind_hotkeys(self):
        """Привязывает горячие клавиши (творческая фича)."""
        # Ctrl+Q — выход
        self.bind("<Control-q>", lambda e: self.quit())
        # Ctrl+S — быстрый экспорт в CSV
        self.bind("<Control-s>", lambda e: self._quick_export())
        # F5 — обновить текущее окно
        self.bind("<F5>", lambda e: self._refresh_current())

    def _quick_export(self):
        """Быстрый экспорт из любого окна (по Ctrl+S)."""
        # Переключаемся на журнал и вызываем экспорт
        self.show_frame("log")
        self.frames["log"]._on_export()

    def _refresh_current(self):
        """Обновляет текущее активное окно (по F5)."""
        # Определяем, какой фрейм сейчас сверху (проверяем через tkraise)
        # В tkinter нет простого способа узнать текущий фрейм, 
        # поэтому будем ориентироваться по кнопкам.
        # Для простоты просто обновляем журнал и историю.
        self.frames["log"]._refresh_data()
        
        # Для окна истории просто перестроим график с текущими настройками
        try:
            self.frames["history"]._on_build()
        except Exception:
            pass # Если поля не заполнены, не страшно

    def _show_about(self):
        """Окно 'О программе'."""
        messagebox.showinfo(
            "О программе",
            "Курсовой Конвертер — валюты и история\n\n"
            "Разработано в рамках итогового задания по информатике.\n"
            "Команда из 4 студентов, направление «Программная инженерия».\n\n"
            "Используемые технологии:\n"
            "• Python + tkinter\n"
            "• Pydantic (валидация)\n"
            "• Matplotlib (графики)\n"
            "• API Frankfurter"
        )