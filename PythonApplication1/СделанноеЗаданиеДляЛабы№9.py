"""
ЛАБОРАТОРНАЯ РАБОТА №9 — tkinter
Тема: Разработка графических пользовательских интерфейсов (GUI)

Файл: Иванов_ЛР9.py
Запуск: python Иванов_ЛР9.py
Выбор задания: python Иванов_ЛР9.py --task=1.1
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import re
import json
import threading
from pathlib import Path
from typing import Any


# ============================================================================
# ЗАДАНИЕ 1.1: Калькулятор ИМТ с тремя менеджерами
# ============================================================================
def task_1_1_bmi():
    """Калькулятор ИМТ: pack + grid + place + валидация."""
    root = tk.Tk()
    root.title("Задание 1.1: Калькулятор ИМТ")
    root.geometry("500x400")

    # === ВЕРХНЯЯ ПАНЕЛЬ (pack) ===
    header = tk.Frame(root, bg="#4a90d9", height=60)
    header.pack(side="top", fill="x")
    tk.Label(header, text="Калькулятор ИМТ", font=("Arial", 20, "bold"),
             fg="white", bg="#4a90d9").pack(pady=10)

    # === ЦЕНТРАЛЬНАЯ ФОРМА (grid) ===
    form = tk.Frame(root, padx=20, pady=20)
    form.pack(fill="both", expand=True)

    def validate_number(new_value: str) -> bool:
        if new_value == "" or new_value == "-":
            return True
        try:
            float(new_value)
            return True
        except ValueError:
            return False

    height_var = tk.StringVar()
    weight_var = tk.StringVar()

    tk.Label(form, text="Рост (см):", font=("Arial", 12)).grid(
        row=0, column=0, sticky="e", padx=10, pady=10)
    height_entry = tk.Entry(form, textvariable=height_var, width=20,
                            validate="key",
                            validatecommand=(root.register(validate_number), "%P"))
    height_entry.grid(row=0, column=1, padx=10, pady=10)

    tk.Label(form, text="Вес (кг):", font=("Arial", 12)).grid(
        row=1, column=0, sticky="e", padx=10, pady=10)
    weight_entry = tk.Entry(form, textvariable=weight_var, width=20,
                            validate="key",
                            validatecommand=(root.register(validate_number), "%P"))
    weight_entry.grid(row=1, column=1, padx=10, pady=10)

    def on_calculate() -> None:
        h_str = height_var.get()
        w_str = weight_var.get()
        if not h_str or not w_str:
            messagebox.showwarning("Внимание", "Заполните оба поля!")
            return
        try:
            h = float(h_str)
            w = float(w_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Введите числа!")
            return
        if not (100 <= h <= 250):
            messagebox.showerror("Ошибка", "Рост должен быть от 100 до 250 см")
            height_entry.config(fg="red")
            return
        if not (20 <= w <= 300):
            messagebox.showerror("Ошибка", "Вес должен быть от 20 до 300 кг")
            weight_entry.config(fg="red")
            return
        height_entry.config(fg="black")
        weight_entry.config(fg="black")
        bmi = w / ((h / 100) ** 2)
        if bmi < 18.5:
            cat = "Недостаточный вес"
        elif bmi < 25:
            cat = "Норма"
        elif bmi < 30:
            cat = "Избыточный вес"
        else:
            cat = "Ожирение"
        messagebox.showinfo("Результат", f"Ваш ИМТ: {bmi:.2f}\nКатегория: {cat}")

    tk.Button(form, text="Рассчитать", command=on_calculate,
              bg="lightgreen", font=("Arial", 12), width=20).grid(
        row=2, column=0, columnspan=2, pady=20)

    def highlight(entry: tk.Entry, var: tk.StringVar, lo: float, hi: float) -> None:
        val = var.get()
        if val:
            try:
                num = float(val)
                entry.config(fg="black" if lo <= num <= hi else "red")
            except ValueError:
                entry.config(fg="red")
        else:
            entry.config(fg="black")

    height_var.trace_add("write", lambda *a: highlight(height_entry, height_var, 100, 250))
    weight_var.trace_add("write", lambda *a: highlight(weight_entry, weight_var, 20, 300))

    # === ПЛАВАЮЩАЯ ПОДСКАЗКА (place) ===
    tk.Label(root, text="Используйте точку как разделитель",
             font=("Arial", 9), fg="gray").place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)

    root.mainloop()


# ============================================================================
# ЗАДАНИЕ 1.2: Форма с полями и переменными
# ============================================================================
def task_1_2_form():
    """Регистрация + таблица пользователей (двойной клик — удаление, кнопка — изменение)."""
    root = tk.Tk()
    root.title("Задание 1.2: Анкета и пользователи")
    root.geometry("700x500")
    root.configure(padx=10, pady=10)

    users_file = Path("users.json")
    users: list[dict[str, Any]] = []

    # === Загрузка/сохранение ===
    def load_users() -> None:
        nonlocal users
        users = []
        if not users_file.exists():
            return
        try:
            data = json.loads(users_file.read_text(encoding="utf-8"))
            if isinstance(data, list):
                users = [u for u in data if isinstance(u, dict)]
        except (json.JSONDecodeError, OSError):
            users = []

    def save_users() -> None:
        try:
            users_file.write_text(
                json.dumps(users, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл:\n{e}", parent=root)

    # === Notebook ===
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    # ============ ВКЛАДКА 1: Регистрация ============
    tab1 = tk.Frame(notebook, padx=20, pady=20)
    notebook.add(tab1, text="Регистрация")

    name_var = tk.StringVar()
    email_var = tk.StringVar()
    age_var = tk.IntVar(value=18)
    gender_var = tk.StringVar(value="male")
    interests: dict[str, tk.BooleanVar] = {
        "Спорт": tk.BooleanVar(), "Музыка": tk.BooleanVar(),
        "Кино": tk.BooleanVar(), "Чтение": tk.BooleanVar(),
    }
    city_var = tk.StringVar(value="Москва")

    tk.Label(tab1, text="Имя:", font=("Arial", 11)).grid(row=0, column=0, sticky="e", pady=5)
    tk.Entry(tab1, textvariable=name_var, width=30).grid(row=0, column=1, pady=5, padx=10)

    tk.Label(tab1, text="Email:", font=("Arial", 11)).grid(row=1, column=0, sticky="e", pady=5)
    tk.Entry(tab1, textvariable=email_var, width=30).grid(row=1, column=1, pady=5, padx=10)

    tk.Label(tab1, text="Возраст:", font=("Arial", 11)).grid(row=2, column=0, sticky="e", pady=5)
    tk.Spinbox(tab1, from_=16, to=100, textvariable=age_var, width=28).grid(
        row=2, column=1, pady=5, padx=10)

    tk.Label(tab1, text="Пол:", font=("Arial", 11)).grid(row=3, column=0, sticky="e", pady=5)
    gf = tk.Frame(tab1)
    gf.grid(row=3, column=1, sticky="w", padx=10)
    for text, val in [("Мужской", "male"), ("Женский", "female"), ("Не указывать", "na")]:
        tk.Radiobutton(gf, text=text, variable=gender_var, value=val).pack(anchor="w")

    tk.Label(tab1, text="Интересы:", font=("Arial", 11)).grid(row=4, column=0, sticky="ne", pady=5)
    inf = tk.Frame(tab1)
    inf.grid(row=4, column=1, sticky="w", padx=10)
    for interest, var in interests.items():
        tk.Checkbutton(inf, text=interest, variable=var).pack(anchor="w")

    tk.Label(tab1, text="Город:", font=("Arial", 11)).grid(row=5, column=0, sticky="e", pady=5)
    ttk.Combobox(tab1, textvariable=city_var, width=28,
                 values=["Москва", "Санкт-Петербург", "Новосибирск", "Казань", "Екатеринбург"],
                 state="readonly").grid(row=5, column=1, pady=5, padx=10)

    def register_user() -> None:
        name = name_var.get().strip()
        email = email_var.get().strip()
        if not name or not email:
            messagebox.showwarning("Внимание", "Заполните имя и email!", parent=root)
            return
        try:
            age = age_var.get()
        except tk.TclError:
            messagebox.showwarning("Внимание", "Некорректный возраст!", parent=root)
            return
        if not (16 <= age <= 100):
            messagebox.showwarning("Внимание", "Возраст должен быть от 16 до 100!", parent=root)
            return

        selected = [i for i, v in interests.items() if v.get()]
        user = {
            "name": name,
            "email": email,
            "age": age,
            "gender": gender_var.get(),
            "interests": ", ".join(selected) if selected else "—",
            "city": city_var.get(),
        }
        users.append(user)
        save_users()
        refresh_tree()
        messagebox.showinfo("Успех", f"Пользователь {user['name']} зарегистрирован!", parent=root)

        # Очистка
        name_var.set("")
        email_var.set("")
        age_var.set(18)
        gender_var.set("male")
        for v in interests.values():
            v.set(False)
        city_var.set("Москва")

    tk.Button(tab1, text="Зарегистрировать", command=register_user,
              bg="lightgreen", width=20).grid(row=6, column=0, columnspan=2, pady=20)

    # ============ ВКЛАДКА 2: Пользователи ============
    tab2 = tk.Frame(notebook, padx=10, pady=10)
    notebook.add(tab2, text="Пользователи")

    columns = ("name", "email", "age", "gender", "interests", "city")
    tree = ttk.Treeview(tab2, columns=columns, show="headings", height=15)
    tree.heading("name", text="Имя")
    tree.heading("email", text="Email")
    tree.heading("age", text="Возраст")
    tree.heading("gender", text="Пол")
    tree.heading("interests", text="Интересы")
    tree.heading("city", text="Город")
    tree.column("name", width=120)
    tree.column("email", width=150)
    tree.column("age", width=60)
    tree.column("gender", width=80)
    tree.column("interests", width=150)
    tree.column("city", width=100)
    tree.pack(fill="both", expand=True, padx=10, pady=10)

    def refresh_tree() -> None:
        for row in tree.get_children():
            tree.delete(row)
        for idx, u in enumerate(users):
            # iid = индекс в users — надёжнее, чем tree.index()
            tree.insert("", tk.END, iid=str(idx), values=(
                u.get("name", ""), u.get("email", ""), u.get("age", ""),
                u.get("gender", ""), u.get("interests", ""), u.get("city", ""),
            ))

    def get_selected_index() -> int | None:
        sel = tree.selection()
        if not sel:
            return None
        try:
            return int(sel[0])
        except ValueError:
            return None

    def delete_selected(event=None) -> None:
        idx = get_selected_index()
        if idx is None or not (0 <= idx < len(users)):
            return
        if messagebox.askyesno("Удаление", f"Удалить {users[idx]['name']}?", parent=root):
            users.pop(idx)
            save_users()
            refresh_tree()

    def edit_selected() -> None:
        idx = get_selected_index()
        if idx is None or not (0 <= idx < len(users)):
            messagebox.showinfo("Инфо", "Выберите запись для изменения", parent=root)
            return
        user = users[idx]

        # Диалог редактирования
        win = tk.Toplevel(root)
        win.title(f"Редактирование: {user['name']}")
        win.geometry("420x380")
        win.grab_set()
        win.transient(root)

        edit_name = tk.StringVar(value=user.get("name", ""))
        edit_email = tk.StringVar(value=user.get("email", ""))
        edit_age = tk.IntVar(value=user.get("age", 18))
        edit_gender = tk.StringVar(value=user.get("gender", "na"))
        edit_city = tk.StringVar(value=user.get("city", "Москва"))

        # Разбор интересов обратно в булевы переменные
        current_interests = set(
            s.strip() for s in str(user.get("interests", "")).split(",") if s.strip() and s.strip() != "—"
        )
        edit_interests = {k: tk.BooleanVar(value=(k in current_interests)) for k in interests}

        tk.Label(win, text="Имя:").grid(row=0, column=0, sticky="e", padx=10, pady=6)
        tk.Entry(win, textvariable=edit_name, width=30).grid(row=0, column=1, pady=6)

        tk.Label(win, text="Email:").grid(row=1, column=0, sticky="e", padx=10, pady=6)
        tk.Entry(win, textvariable=edit_email, width=30).grid(row=1, column=1, pady=6)

        tk.Label(win, text="Возраст:").grid(row=2, column=0, sticky="e", padx=10, pady=6)
        tk.Spinbox(win, from_=16, to=100, textvariable=edit_age, width=28).grid(row=2, column=1, pady=6)

        tk.Label(win, text="Пол:").grid(row=3, column=0, sticky="ne", padx=10, pady=6)
        egf = tk.Frame(win)
        egf.grid(row=3, column=1, sticky="w", pady=6)
        for text, val in [("Мужской", "male"), ("Женский", "female"), ("Не указывать", "na")]:
            tk.Radiobutton(egf, text=text, variable=edit_gender, value=val).pack(anchor="w")

        tk.Label(win, text="Интересы:").grid(row=4, column=0, sticky="ne", padx=10, pady=6)
        eif = tk.Frame(win)
        eif.grid(row=4, column=1, sticky="w", pady=6)
        for interest, var in edit_interests.items():
            tk.Checkbutton(eif, text=interest, variable=var).pack(anchor="w")

        tk.Label(win, text="Город:").grid(row=5, column=0, sticky="e", padx=10, pady=6)
        ttk.Combobox(win, textvariable=edit_city, width=28,
                     values=["Москва", "Санкт-Петербург", "Новосибирск", "Казань", "Екатеринбург"],
                     state="readonly").grid(row=5, column=1, pady=6)

        def save_edit() -> None:
            name = edit_name.get().strip()
            email = edit_email.get().strip()
            if not name or not email:
                messagebox.showwarning("Внимание", "Имя и email не могут быть пустыми!", parent=win)
                return
            try:
                age = edit_age.get()
            except tk.TclError:
                messagebox.showwarning("Внимание", "Некорректный возраст!", parent=win)
                return
            if not (16 <= age <= 100):
                messagebox.showwarning("Внимание", "Возраст должен быть от 16 до 100!", parent=win)
                return

            selected = [i for i, v in edit_interests.items() if v.get()]
            user["name"] = name
            user["email"] = email
            user["age"] = age
            user["gender"] = edit_gender.get()
            user["interests"] = ", ".join(selected) if selected else "—"
            user["city"] = edit_city.get()
            save_users()
            refresh_tree()
            win.destroy()
            messagebox.showinfo("Успех", "Запись обновлена", parent=root)

        tk.Button(win, text="Сохранить", command=save_edit,
                  bg="lightgreen", width=15).grid(row=6, column=0, columnspan=2, pady=16)

    # Двойной клик по строке — удаление
    tree.bind("<Double-Button-1>", delete_selected)

    btn_frame = tk.Frame(tab2)
    btn_frame.pack(fill="x", padx=10, pady=5)
    tk.Button(btn_frame, text="Изменить", command=edit_selected,
              bg="lightblue", width=15).pack(side="left", padx=5)
    tk.Button(btn_frame, text="Удалить", command=delete_selected,
              bg="lightcoral", width=15).pack(side="left", padx=5)

    # Загрузка и первичное заполнение
    load_users()
    refresh_tree()
    root.mainloop()


# ============================================================================
# ЗАДАНИЕ 1.3: Конвертер единиц
# ============================================================================
def task_1_3_converter():
    """Конвертер: длина, масса, температура."""
    root = tk.Tk()
    root.title("Задание 1.3: Конвертер единиц")
    root.geometry("450x350")
    root.configure(padx=20, pady=20)

    LENGTH = {"Миллиметры": 0.001, "Сантиметры": 0.01, "Метры": 1.0, "Километры": 1000.0}
    MASS = {"Граммы": 0.001, "Килограммы": 1.0, "Тонны": 1000.0}
    TEMP = ["Цельсий", "Фаренгейт", "Кельвин"]

    type_var = tk.StringVar(value="Длина")
    value_var = tk.StringVar()
    from_var = tk.StringVar()
    to_var = tk.StringVar()
    result_var = tk.StringVar(value="—")

    tk.Label(root, text="Тип:", font=("Arial", 11)).grid(row=0, column=0, sticky="e", pady=8)
    ttk.Combobox(root, textvariable=type_var, width=25,
                 values=["Длина", "Масса", "Температура"],
                 state="readonly").grid(row=0, column=1, pady=8, padx=10)

    tk.Label(root, text="Значение:", font=("Arial", 11)).grid(row=1, column=0, sticky="e", pady=8)

    def validate_num(new_value: str) -> bool:
        if new_value == "" or new_value == "-":
            return True
        try:
            float(new_value)
            return True
        except ValueError:
            return False

    tk.Entry(root, textvariable=value_var, width=28, validate="key",
             validatecommand=(root.register(validate_num), "%P")).grid(
        row=1, column=1, pady=8, padx=10)

    tk.Label(root, text="Из:", font=("Arial", 11)).grid(row=2, column=0, sticky="e", pady=8)
    from_combo = ttk.Combobox(root, textvariable=from_var, width=25, state="readonly")
    from_combo.grid(row=2, column=1, pady=8, padx=10)

    tk.Label(root, text="В:", font=("Arial", 11)).grid(row=3, column=0, sticky="e", pady=8)
    to_combo = ttk.Combobox(root, textvariable=to_var, width=25, state="readonly")
    to_combo.grid(row=3, column=1, pady=8, padx=10)

    tk.Label(root, text="Результат:", font=("Arial", 11)).grid(row=4, column=0, sticky="e", pady=8)
    tk.Label(root, textvariable=result_var, font=("Arial", 12, "bold"),
             fg="blue").grid(row=4, column=1, sticky="w", padx=10)

    def units_for(t: str) -> list[str]:
        return list(LENGTH.keys()) if t == "Длина" else list(MASS.keys()) if t == "Масса" else TEMP

    def on_type(*args) -> None:
        units = units_for(type_var.get())
        from_combo["values"] = units
        to_combo["values"] = units
        from_var.set(units[0])
        to_var.set(units[1] if len(units) > 1 else units[0])
        recalc()

    def convert_temp(val: float, f: str, t: str) -> float:
        c = val if f == "Цельсий" else (val - 32) * 5 / 9 if f == "Фаренгейт" else val - 273.15
        return c if t == "Цельсий" else c * 9 / 5 + 32 if t == "Фаренгейт" else c + 273.15

    def recalc(*args) -> None:
        s = value_var.get()
        if not s:
            result_var.set("—")
            return
        try:
            val = float(s)
        except ValueError:
            result_var.set("—")
            return
        f, t = from_var.get(), to_var.get()
        if not f or not t:
            return
        try:
            if type_var.get() == "Длина":
                r = val * LENGTH[f] / LENGTH[t]
            elif type_var.get() == "Масса":
                r = val * MASS[f] / MASS[t]
            else:
                r = convert_temp(val, f, t)
            result_var.set(f"{r:.4f} {t}")
        except KeyError:
            result_var.set("—")

    type_var.trace_add("write", on_type)
    value_var.trace_add("write", recalc)
    from_var.trace_add("write", recalc)
    to_var.trace_add("write", recalc)
    on_type()
    root.mainloop()


# ============================================================================
# ЗАДАНИЕ 2.1: Рисование мышью на Canvas
# ============================================================================
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

def task_2_1_draw():
    """Canvas: рисование + сохранение в PostScript + загрузка."""
    root = tk.Tk()
    root.title("Задание 2.1: Рисование мышью")
    root.geometry("650x600")

    top = tk.Frame(root)
    top.pack(fill="x", padx=10, pady=5)

    tk.Label(top, text="Цвет:").pack(side="left")
    color_var = tk.StringVar(value="black")
    ttk.Combobox(top, textvariable=color_var, width=10, state="readonly",
                 values=["black", "red", "blue", "green", "purple", "orange"]).pack(side="left", padx=5)

    tk.Label(top, text="Толщина:").pack(side="left", padx=(15, 0))
    width_var = tk.IntVar(value=3)
    tk.Scale(top, from_=1, to=10, orient="horizontal",
             variable=width_var, length=150).pack(side="left", padx=5)

    canvas = tk.Canvas(root, bg="white", width=600, height=450)
    canvas.pack(padx=10, pady=10)

    last_x = [None]
    last_y = [None]
    images = []  # Чтобы сборщик мусора не удалил картинки

    def on_press(e):
        last_x[0] = e.x
        last_y[0] = e.y

    def on_drag(e):
        if last_x[0] is not None and last_y[0] is not None:
            canvas.create_line(last_x[0], last_y[0], e.x, e.y,
                               fill=color_var.get(), width=width_var.get(),
                               capstyle="round", smooth=True)
        last_x[0] = e.x
        last_y[0] = e.y

    def on_release(e=None):
        last_x[0] = None
        last_y[0] = None

    canvas.bind("<Button-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    canvas.bind("<ButtonRelease-1>", on_release)
    root.bind("<ButtonRelease-1>", on_release, add="+")

    # === Сохранение в PostScript ===
    def save_image():
        if not canvas.find_all():
            messagebox.showinfo("Пусто", "На холсте ничего не нарисовано", parent=root)
            return
        path = filedialog.asksaveasfilename(
            parent=root,
            defaultextension=".png",
            filetypes=[("PostScript", "*.ps"), ("Все файлы", "*.*")],
            title="Сохранить рисунок как..."
        )
        if not path:
            return
        try:
            canvas.postscript(file=path, colormode="color",
                              x=0, y=0,
                              width=canvas.winfo_width(),
                              height=canvas.winfo_height())
            messagebox.showinfo("Успех", "Сохранено в " + Path(path).name, parent=root)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e), parent=root)

    # === Загрузка картинки ===
    def open_image():
        path = filedialog.askopenfilename(
            parent=root,
            filetypes=[("Картинки", "*.png *.gif *.jpg *.jpeg *.bmp"), ("Все файлы", "*.*")],
            title="Открыть рисунок"
        )
        if not path:
            return
            
        ext = Path(path).suffix.lower()
        if ext == ".png":
            messagebox.showwarning(
                "Формат",
                "Программа не умеет открывать .ps напрямую.\n"
                "Сначала сконвертируйте его в .png или .jpg.",
                parent=root
            )
            return

        try:
            # Пытаемся открыть стандартным Tkinter
            img = tk.PhotoImage(file=str(Path(path).resolve()))
            canvas.delete("all")
            canvas.create_image(0, 0, anchor="nw", image=img)
            images.append(img)
            messagebox.showinfo("Успех", "Загружено " + Path(path).name, parent=root)
            
        except tk.TclError:
            # Если Tkinter не смог прочитать PNG, пробуем через Pillow
            try:
                from PIL import Image, ImageTk
                import PIL.EpsImagePlugin
                
                # Принудительно отключаем Ghostscript
                PIL.EpsImagePlugin.gs_windows_binary = False
                PIL.EpsImagePlugin.gs_binary = False
                
                # Открываем файл. Если это не .ps, Pillow не будет искать Ghostscript.
                # Явно передаем расширение, чтобы он не пытался угадать формат по содержимому.
                pil_img = Image.open(path, formats=[ext.replace('.', '').upper()])
                
                if pil_img.mode not in ("RGB", "RGBA"):
                    pil_img = pil_img.convert("RGB")
                
                img = ImageTk.PhotoImage(pil_img)
                canvas.delete("all")
                canvas.create_image(0, 0, anchor="nw", image=img)
                images.append(img)
                messagebox.showinfo("Успех", "Загружено (через Pillow) " + Path(path).name, parent=root)
                
            except ImportError:
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось открыть картинку. Tkinter не понимает этот формат.\n\n"
                    "Установите библиотеку Pillow в консоли:\n"
                    "pip install Pillow",
                    parent=root
                )
            except Exception as e:
                messagebox.showerror("Ошибка", "Не удалось открыть файл:\n" + str(e), parent=root)

    btn_frame = tk.Frame(root)
    btn_frame.pack(pady=5)
    tk.Button(btn_frame, text="Очистить", command=lambda: canvas.delete("all"),
              bg="lightcoral", width=15).pack(side="left", padx=5)
    tk.Button(btn_frame, text="Сохранить как...", command=save_image,
              bg="lightgreen", width=15).pack(side="left", padx=5)
    tk.Button(btn_frame, text="Открыть рисунок", command=open_image,
              bg="lightblue", width=15).pack(side="left", padx=5)

    root.mainloop()

# ============================================================================
# ЗАДАНИЕ 2.2: Поиск с мгновенной фильтрацией
# ============================================================================
def task_2_2_filter():
    """Listbox с фильтрацией по вводу, двойной клик — удаление."""
    root = tk.Tk()
    root.title("Задание 2.2: Фильтрация")
    root.geometry("400x500")
    root.configure(padx=20, pady=20)

    all_names: list[str] = [
        "Александр", "Алексей", "Анастасия", "Андрей", "Анна",
        "Борис", "Валентина", "Василий", "Вера", "Виктор",
        "Галина", "Дмитрий", "Евгений", "Екатерина", "Елена",
        "Иван", "Ирина", "Константин", "Людмила", "Мария",
    ]

    tk.Label(root, text="Поиск:", font=("Arial", 12)).pack(anchor="w")
    search_var = tk.StringVar()
    tk.Entry(root, textvariable=search_var, width=40).pack(pady=5)

    lb = tk.Listbox(root, font=("Arial", 12), height=15)
    lb.pack(fill="both", expand=True, pady=10)

    def refresh(items: list[str]) -> None:
        lb.delete(0, tk.END)
        for n in items:
            lb.insert(tk.END, n)

    def on_type(*args) -> None:
        q = search_var.get().lower()
        filtered = [n for n in all_names if q in n.lower()]
        refresh(filtered)

    def on_select(e) -> None:
        sel = lb.curselection()
        if sel:
            messagebox.showinfo("Выбрано", lb.get(sel[0]))

    def on_double(e) -> None:
        sel = lb.curselection()
        if sel:
            name = lb.get(sel[0])
            if name in all_names:
                all_names.remove(name)
            on_type()

    search_var.trace_add("write", on_type)
    lb.bind("<<ListboxSelect>>", on_select)
    lb.bind("<Double-Button-1>", on_double)

    refresh(all_names)
    root.mainloop()


# ============================================================================
# ЗАДАНИЕ 2.3: Форма с продвинутой валидацией
# ============================================================================
def task_2_3_validation():
    """Регистрация: логин, email, пароль, подтверждение + кнопка активируется."""
    root = tk.Tk()
    root.title("Задание 2.3: Валидация")
    root.geometry("500x400")
    root.configure(padx=20, pady=20)

    login_var = tk.StringVar()
    email_var = tk.StringVar()
    pass_var = tk.StringVar()
    confirm_var = tk.StringVar()

    def is_login(v: str) -> bool:
        return bool(re.fullmatch(r"[A-Za-z0-9]{3,20}", v))

    def is_email(v: str) -> bool:
        return bool(re.fullmatch(r"[^@]+@[^@]+\.[^@]+", v))

    def is_pass(v: str) -> bool:
        return bool(re.fullmatch(r"(?=.*\d)(?=.*[A-Z]).{8,}", v))

    rows = [
        ("Логин (3-20, буквы/цифры):", login_var, is_login),
        ("Email:", email_var, is_email),
        ("Пароль (8+, цифра, заглавная):", pass_var, is_pass),
        ("Подтверждение пароля:", confirm_var, lambda v: v == pass_var.get() and v != ""),
    ]

    entries: list[tk.Entry] = []
    for i, (label, var, _) in enumerate(rows):
        tk.Label(root, text=label, font=("Arial", 10)).grid(row=i, column=0, sticky="e", pady=6)
        e = tk.Entry(root, textvariable=var, width=30, show="*" if "Пароль" in label else "")
        e.grid(row=i, column=1, pady=6, padx=10)
        entries.append(e)

    reg_btn = tk.Button(root, text="Зарегистрировать", state="disabled",
                        bg="lightgreen", width=25)
    reg_btn.grid(row=4, column=0, columnspan=2, pady=20)

    def validate_all(*args) -> None:
        all_ok = True
        for (_, var, validator), entry in zip(rows, entries):
            v = var.get()
            if v and validator(v):
                entry.config(fg="green")
            elif v:
                entry.config(fg="red")
                all_ok = False
            else:
                entry.config(fg="black")
                all_ok = False
        reg_btn.config(state="normal" if all_ok else "disabled")

    for _, var, _ in rows:
        var.trace_add("write", validate_all)

    def on_register() -> None:
        messagebox.showinfo("Успех", f"Пользователь {login_var.get()} зарегистрирован!")

    reg_btn.config(command=on_register)
    root.mainloop()


# ============================================================================
# ЗАДАНИЕ 3.1: Многостраничное приложение (табы)
# ============================================================================
def task_3_1_tabs():
    """ttk.Notebook: Данные, График, Настройки."""
    root = tk.Tk()
    root.title("Задание 3.1: Вкладки")
    root.geometry("600x500")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    # --- Вкладка 1: Данные ---
    tab1 = tk.Frame(notebook)
    notebook.add(tab1, text="Данные")

    data_var = tk.StringVar(value="10,20,30,25,15")
    tk.Label(tab1, text="Числа (через запятую):", font=("Arial", 11)).pack(pady=10)
    tk.Entry(tab1, textvariable=data_var, width=40).pack(pady=5)

    # --- Вкладка 2: График ---
    tab2 = tk.Frame(notebook)
    notebook.add(tab2, text="График")

    canvas = tk.Canvas(tab2, bg="white")
    canvas.pack(fill="both", expand=True, padx=10, pady=10)

    def draw_graph(*args) -> None:
        canvas.delete("all")
        try:
            values = [float(x.strip()) for x in data_var.get().split(",") if x.strip()]
        except ValueError:
            return
        if not values:
            return
        w = canvas.winfo_width() or 500
        h = canvas.winfo_height() or 400
        max_v = max(values) or 1
        bar_w = w / (len(values) + 1)
        for i, v in enumerate(values):
            x0 = i * bar_w + bar_w * 0.2
            x1 = (i + 1) * bar_w - bar_w * 0.2
            y0 = h - (v / max_v) * (h - 50)
            canvas.create_rectangle(x0, y0, x1, h, fill="steelblue")
            canvas.create_text((x0 + x1) / 2, y0 - 10, text=str(v), font=("Arial", 10))

    data_var.trace_add("write", draw_graph)
    canvas.bind("<Configure>", draw_graph)

    # --- Вкладка 3: Настройки ---
    tab3 = tk.Frame(notebook)
    notebook.add(tab3, text="Настройки")

    theme_var = tk.StringVar(value="light")
    tk.Label(tab3, text="Тема:", font=("Arial", 11)).pack(pady=10)
    tk.Radiobutton(tab3, text="Светлая", variable=theme_var, value="light").pack(anchor="w", padx=20)
    tk.Radiobutton(tab3, text="Тёмная", variable=theme_var, value="dark").pack(anchor="w", padx=20)

    show_grid = tk.BooleanVar(value=True)
    tk.Checkbutton(tab3, text="Показывать сетку", variable=show_grid).pack(anchor="w", padx=20, pady=10)

    font_size = tk.IntVar(value=11)
    tk.Label(tab3, text="Размер шрифта:").pack(anchor="w", padx=20)
    tk.Scale(tab3, from_=8, to=20, orient="horizontal", variable=font_size,
             length=200).pack(anchor="w", padx=20)

    def apply_theme(*args) -> None:
        bg = "#f0f0f0" if theme_var.get() == "light" else "#333333"
        for tab in (tab1, tab2, tab3):
            tab.config(bg=bg)
        canvas.config(bg="white" if theme_var.get() == "light" else "#222222")

    theme_var.trace_add("write", apply_theme)
    root.mainloop()


# ============================================================================
# ЗАДАНИЕ 3.2: Менеджер задач с автосохранением
# ============================================================================
def task_3_2_todo():
    """To-Do List: добавление, удаление, отметка, автосохранение."""
    root = tk.Tk()
    root.title("Задание 3.2: Менеджер задач")
    root.geometry("600x500")

    tasks_file = Path("tasks.json")
    tasks: list[dict[str, Any]] = []

    def load_tasks() -> None:
        nonlocal tasks
        if tasks_file.exists():
            try:
                tasks = json.loads(tasks_file.read_text(encoding="utf-8"))
            except Exception:
                tasks = []
        refresh()

    def save_tasks() -> None:
        tasks_file.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")

    def refresh() -> None:
        listbox.delete(0, tk.END)
        for i, t in enumerate(tasks):
            mark = "✓ " if t.get("done") else "  "
            listbox.insert(tk.END, f"{mark}{i+1}. {t['text']}")

    top = tk.Frame(root, bg="lightgray", padx=10, pady=10)
    top.pack(side="top", fill="x")
    entry = tk.Entry(top, width=40, font=("Arial", 11))
    entry.pack(side="left", padx=5)

    def add_task(*args) -> None:
        text = entry.get().strip()
        if not text:
            return
        tasks.append({"text": text, "done": False})
        entry.delete(0, tk.END)
        save_tasks()
        refresh()

    tk.Button(top, text="Добавить", command=add_task, bg="lightgreen").pack(side="left", padx=5)
    entry.bind("<Return>", add_task)
    root.bind("<Control-n>", lambda e: entry.focus_set())

    listbox = tk.Listbox(root, font=("Arial", 11))
    listbox.pack(fill="both", expand=True, padx=10, pady=10)

    bottom = tk.Frame(root, bg="lightgray", padx=10, pady=10)
    bottom.pack(side="bottom", fill="x")

    def delete_task(*args) -> None:
        sel = listbox.curselection()
        if sel:
            tasks.pop(sel[0])
            save_tasks()
            refresh()

    def toggle_task(*args) -> None:
        sel = listbox.curselection()
        if sel:
            tasks[sel[0]]["done"] = not tasks[sel[0]]["done"]
            save_tasks()
            refresh()

    tk.Button(bottom, text="Удалить", command=delete_task, bg="lightcoral").pack(side="left", padx=5)
    tk.Button(bottom, text="Отметить выполненной", command=toggle_task,
              bg="lightblue").pack(side="left", padx=5)
    listbox.bind("<Double-Button-1>", toggle_task)
    root.bind("<Delete>", delete_task)

    def on_close() -> None:
        if tasks and messagebox.askyesno("Выход", "Сохранить задачи перед выходом?"):
            save_tasks()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)

    def autosave() -> None:
        if tasks:
            save_tasks()
        root.after(30000, autosave)

    root.after(30000, autosave)
    load_tasks()
    root.mainloop()


# ============================================================================
# ЗАДАНИЕ 3.3: Интеграция GUI с файлами и API
# ============================================================================
def task_3_3_api():
    """Аналитик: CSV-превью, скачивание API в потоке, Progressbar."""
    root = tk.Tk()
    root.title("Задание 3.3: Аналитик данных")
    root.geometry("700x550")

    text = tk.Text(root, font=("Consolas", 10), wrap="word")
    text.pack(fill="both", expand=True, padx=10, pady=10)

    progress = ttk.Progressbar(root, mode="indeterminate")
    progress.pack(fill="x", padx=10)

    btn_frame = tk.Frame(root)
    btn_frame.pack(fill="x", padx=10, pady=5)

    def open_csv() -> None:
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("Все файлы", "*.*")])
        if not path:
            return
        try:
            lines = Path(path).read_text(encoding="utf-8").splitlines()[:5]
            text.delete("1.0", tk.END)
            text.insert("1.0", f"--- Превью {Path(path).name} (первые 5 строк) ---\n")
            text.insert(tk.END, "\n".join(lines))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def download_api() -> None:
        progress.start(10)
        text.delete("1.0", tk.END)
        text.insert("1.0", "Загрузка данных из API...\n")

        def worker() -> None:
            try:
                import requests
                r = requests.get("https://jsonplaceholder.typicode.com/users", timeout=10)
                r.raise_for_status()
                data = r.json()
                Path("users.json").write_text(
                    json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                root.after(0, lambda d=data: show_result(d))
            except Exception as e:
                error_message = str(e)

                def show_error() -> None:
                    messagebox.showerror("Ошибка", error_message)

                root.after(0, show_error)
            finally:
                root.after(0, progress.stop)

        def show_result(data: list[dict]) -> None:
            text.delete("1.0", tk.END)
            text.insert("1.0", f"Загружено {len(data)} пользователей.\n")
            for u in data[:5]:
                text.insert(tk.END, f"  {u['id']}. {u['name']} — {u['email']}\n")
            text.insert(tk.END, "\nСохранено в users.json")

        threading.Thread(target=worker, daemon=True).start()

    tk.Button(btn_frame, text="Выбрать CSV", command=open_csv, width=15).pack(side="left", padx=5)
    tk.Button(btn_frame, text="Скачать из API", command=download_api,
              width=15, bg="lightgreen").pack(side="left", padx=5)

    root.mainloop()


# ============================================================================
# ГЛАВНОЕ МЕНЮ
# ============================================================================
def show_menu() -> None:
    """Меню выбора задания."""
    tasks = {
        "1.1": ("Калькулятор ИМТ", task_1_1_bmi),
        "1.2": ("Форма с полями", task_1_2_form),
        "1.3": ("Конвертер единиц", task_1_3_converter),
        "2.1": ("Рисование мышью", task_2_1_draw),
        "2.2": ("Поиск с фильтрацией", task_2_2_filter),
        "2.3": ("Валидация формы", task_2_3_validation),
        "3.1": ("Многостраничное приложение", task_3_1_tabs),
        "3.2": ("Менеджер задач", task_3_2_todo),
        "3.3": ("Интеграция с API", task_3_3_api),
    }

    print("=" * 60)
    print("ЛАБОРАТОРНАЯ РАБОТА №9 — tkinter")
    print("=" * 60)
    for key, (name, _) in tasks.items():
        print(f"  {key}. {name}")
    print("=" * 60)

    while True:
        choice = input("\n➤ Выберите задание (1.1–3.3) или 'q' для выхода: ").strip()
        if choice.lower() == "q":
            print("До встречи!")
            break
        if choice in tasks:
            name, func = tasks[choice]
            print(f"\n Запуск: {name}\n")
            try:
                func()
            except Exception as e:
                print(f"Ошибка: {e}")
            print("\nОкно закрыто. Выберите следующее задание или 'q'.")
        else:
            print("Неверный выбор.")


if __name__ == "__main__":
    show_menu()
