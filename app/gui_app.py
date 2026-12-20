import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2
from psycopg2 import Error
import json

# ============================================
# Конфигурация
# ============================================
DB_CONFIG = {
    "host": "localhost",
    "port": 5434,
    "dbname": "ecology_db",
}

USERS = {
    "analyst": {
        "user": "test_analyst",
        "password": "test_pass_analyst",
        "label": "Аналитик",
    },
    "regional_inspector": {
        "user": "test_inspector",
        "password": "test_pass_inspector",
        "label": "Региональный инспектор",
    },
    "admin_app": {
        "user": "test_admin",
        "password": "test_pass_admin",
        "label": "Администратор",
    },
}

# ============================================
# Стили (по мотивам примера: тёмно-бирюзовый акцент, светлый фон)
# ============================================
STYLE = {
    "bg": "#f0f4fa",
    "fg": "#1f2d3d",
    "accent": "#1f5fa8",
    "accent_hover": "#2a70c0",
    "border": "#c6d3e2",
    "table_bg": "#ffffff",
    "table_alt": "#f5f8fc",
    "header_bg": "#e6eef7",
    "selection_bg": "#cfe0f2",
    "selection_fg": "#152c40",
    "heading_fg": "#153a66",
}


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Система оценки рисков здоровью населения")
        self.root.geometry("1280x820")
        self.root.configure(bg=STYLE["bg"])
        self.conn = None
        self.current_role = None
        self._apply_ttk_style()
        self.show_login()

    # ============================================
    # Стили ttk
    # ============================================
    def _apply_ttk_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("TFrame", background=STYLE["bg"])
        style.configure("TLabel", background=STYLE["bg"], foreground=STYLE["fg"], font=("Segoe UI", 10))
        style.configure("Heading.TLabel", background=STYLE["bg"], foreground=STYLE["heading_fg"], font=("Segoe UI", 16, "bold"))
        style.configure("Section.TLabel", background=STYLE["bg"], foreground=STYLE["fg"], font=("Segoe UI", 11, "bold"))

        style.configure("TButton",
                        background="#ffffff",
                        foreground=STYLE["fg"],
                        borderwidth=1,
                        relief="flat",
                        padding=(10, 6),
                        font=("Segoe UI", 10))
        style.map("TButton",
                  background=[("active", "#e8f0f7"), ("disabled", "#e7ebef")],
                  foreground=[("disabled", "#8d99a6")])

        style.configure("Primary.TButton",
                        background=STYLE["accent"],
                        foreground="#ffffff",
                        borderwidth=0,
                        padding=(12, 7),
                        font=("Segoe UI", 10, "bold"))
        style.map("Primary.TButton",
                  background=[("active", STYLE["accent_hover"])])

        style.configure("TNotebook", background=STYLE["bg"], borderwidth=0)
        style.configure("TNotebook.Tab",
                        background="#e7edf1",
                        foreground=STYLE["fg"],
                        padding=(16, 8),
                        font=("Segoe UI", 10))
        style.map("TNotebook.Tab",
                  background=[("selected", "#ffffff")],
                  foreground=[("selected", STYLE["accent"])])

        style.configure("Treeview",
                        background=STYLE["table_bg"],
                        fieldbackground=STYLE["table_bg"],
                        foreground=STYLE["fg"],
                        rowheight=26,
                        borderwidth=1,
                        relief="flat",
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading",
                        background=STYLE["header_bg"],
                        foreground=STYLE["fg"],
                        relief="flat",
                        font=("Segoe UI", 9, "bold"))
        style.map("Treeview",
                  background=[("selected", STYLE["selection_bg"])],
                  foreground=[("selected", STYLE["selection_fg"])])

        style.configure("TEntry", fieldbackground="#ffffff", padding=4)
        style.configure("TCombobox", fieldbackground="#ffffff", padding=4)

    # ============================================
    # Авторизация
    # ============================================
    def show_login(self):
        for w in self.root.winfo_children():
            w.destroy()

        frame = ttk.Frame(self.root, padding=30)
        frame.pack(expand=True)

        ttk.Label(frame, text="Вход в систему", style="Heading.TLabel").pack(pady=10)

        ttk.Label(frame, text="Роль:").pack(anchor="w")
        self.role_var = tk.StringVar(value="analyst")
        role_combo = ttk.Combobox(
            frame, textvariable=self.role_var,
            values=list(USERS.keys()), state="readonly", width=35,
        )
        role_combo.pack(fill="x", pady=5)

        ttk.Label(frame, text="Пароль:").pack(anchor="w")
        self.password_entry = ttk.Entry(frame, show="*", width=35)
        self.password_entry.pack(fill="x", pady=5)

        ttk.Button(frame, text="Войти", style="Primary.TButton", command=self.login).pack(pady=15)

    def login(self):
        role_key = self.role_var.get()
        if role_key not in USERS:
            messagebox.showerror("Ошибка", f"Неизвестная роль: {role_key}")
            return

        password = self.password_entry.get()
        user_info = USERS[role_key]

        if password != user_info["password"]:
            messagebox.showerror("Ошибка", "Неверный пароль")
            return

        try:
            self.conn = psycopg2.connect(
                host=DB_CONFIG["host"],
                port=DB_CONFIG["port"],
                dbname=DB_CONFIG["dbname"],
                user=user_info["user"],
                password=user_info["password"],
                client_encoding="UTF8",
            )
            self.conn.autocommit = True
            self.current_role = role_key
            self.show_main()
        except Error as e:
            messagebox.showerror("Ошибка подключения", str(e))

    # ============================================
    # Главное окно
    # ============================================
    def show_main(self):
        for w in self.root.winfo_children():
            w.destroy()

        # Верхняя панель
        top = ttk.Frame(self.root, padding=(20, 12))
        top.pack(fill="x")
        ttk.Label(top, text="Система оценки рисков здоровью населения", style="Heading.TLabel").pack(side="left")
        ttk.Label(top, text=f"Роль: {USERS[self.current_role]['label']}", style="Section.TLabel").pack(side="right")

        # Вкладки
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        self.tab_emissions = ttk.Frame(notebook)
        self.tab_morbidity = ttk.Frame(notebook)
        self.tab_industry = ttk.Frame(notebook)
        self.tab_ranking = ttk.Frame(notebook)
        self.tab_risk = ttk.Frame(notebook)

        notebook.add(self.tab_emissions, text="Выбросы")
        notebook.add(self.tab_morbidity, text="Заболеваемость")
        notebook.add(self.tab_industry, text="Промышленность")
        notebook.add(self.tab_ranking, text="Рейтинг регионов")
        notebook.add(self.tab_risk, text="Оценка риска")

        if self.current_role == "admin_app":
            self.tab_audit = ttk.Frame(notebook)
            notebook.add(self.tab_audit, text="Аудит")
            self.build_audit_tab()

        self.build_emissions_tab()
        self.build_morbidity_tab()
        self.build_industry_tab()
        self.build_ranking_tab()
        self.build_risk_tab()

    # ============================================
    # Вспомогательные методы
    # ============================================
    def _make_tree(self, parent, columns, headers, widths=None):
        tree = ttk.Treeview(parent, columns=columns, show="headings")
        for i, col in enumerate(columns):
            tree.heading(col, text=headers[i])
            tree.column(col, width=(widths[i] if widths else 150), anchor="w")
        tree.pack(fill="both", expand=True, padx=8, pady=8)
        return tree

    def _clear_tree(self, tree):
        for row in tree.get_children():
            tree.delete(row)

    def _btn(self, parent, text, command, primary=False):
        style = "Primary.TButton" if primary else "TButton"
        return ttk.Button(parent, text=text, style=style, command=command)

    # ============================================
    # Вкладка «Выбросы»
    # ============================================
    def build_emissions_tab(self):
        top = ttk.Frame(self.tab_emissions, padding=(10, 10, 10, 0))
        top.pack(fill="x")

        ttk.Label(top, text="Регион:").pack(side="left")
        self.filter_region = ttk.Combobox(top, width=25, state="readonly")
        self.filter_region.pack(side="left", padx=5)

        ttk.Label(top, text="Год:").pack(side="left")
        self.filter_year = ttk.Combobox(top, width=10, state="readonly")
        self.filter_year.pack(side="left", padx=5)

        self._btn(top, "Применить фильтр", self.load_emissions, primary=True).pack(side="left", padx=5)
        self._btn(top, "Сбросить", self.reset_filters).pack(side="left", padx=5)

        if self.current_role == "admin_app":
            self._btn(top, "Добавить", self.add_emission).pack(side="right", padx=3)
            self._btn(top, "Редактировать", self.edit_emission).pack(side="right", padx=3)
            self._btn(top, "Удалить", self.delete_emission).pack(side="right", padx=3)

        self.tree_emissions = self._make_tree(
            self.tab_emissions,
            ("id", "region", "year", "pollutant", "volume"),
            ("ID", "Регион", "Год", "Вещество", "Объём, т"),
            (60, 200, 70, 180, 120),
        )

        self.load_filters()
        self.load_emissions()

    def load_filters(self):
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT name FROM region ORDER BY name")
                self.filter_region["values"] = ["Все"] + [r[0] for r in cur.fetchall()]
                self.filter_region.set("Все")

                cur.execute("SELECT year FROM year ORDER BY year")
                self.filter_year["values"] = ["Все"] + [str(r[0]) for r in cur.fetchall()]
                self.filter_year.set("Все")
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка", str(e))

    def reset_filters(self):
        self.filter_region.set("Все")
        self.filter_year.set("Все")
        self.load_emissions()

    def load_emissions(self):
        self._clear_tree(self.tree_emissions)
        try:
            with self.conn.cursor() as cur:
                query = """
                    SELECT e.id, r.name, y.year, p.name, e.volume_tons
                    FROM emission e
                    JOIN region r ON e.region_id = r.id
                    JOIN year y ON e.year_id = y.id
                    JOIN pollutant p ON e.pollutant_id = p.id
                    WHERE 1=1
                """
                params = []
                if self.filter_region.get() and self.filter_region.get() != "Все":
                    query += " AND r.name = %s"
                    params.append(self.filter_region.get())
                if self.filter_year.get() and self.filter_year.get() != "Все":
                    query += " AND y.year = %s"
                    params.append(int(self.filter_year.get()))
                query += " ORDER BY e.id"
                cur.execute(query, params)
                for row in cur.fetchall():
                    self.tree_emissions.insert("", "end", values=row)
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка", str(e))

    def add_emission(self):
        self._emission_form("Добавить выброс")

    def edit_emission(self):
        selected = self.tree_emissions.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись")
            return
        values = self.tree_emissions.item(selected[0])["values"]
        self._emission_form("Редактировать выброс", values)

    def _emission_form(self, title, values=None):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry("420x320")
        win.configure(bg=STYLE["bg"])

        ttk.Label(win, text="Регион:").pack(anchor="w", padx=12, pady=(12, 2))
        region_combo = ttk.Combobox(win, state="readonly")
        region_combo.pack(fill="x", padx=12)

        ttk.Label(win, text="Год:").pack(anchor="w", padx=12, pady=(8, 2))
        year_combo = ttk.Combobox(win, state="readonly")
        year_combo.pack(fill="x", padx=12)

        ttk.Label(win, text="Вещество:").pack(anchor="w", padx=12, pady=(8, 2))
        pollutant_combo = ttk.Combobox(win, state="readonly")
        pollutant_combo.pack(fill="x", padx=12)

        ttk.Label(win, text="Объём, т:").pack(anchor="w", padx=12, pady=(8, 2))
        volume_entry = ttk.Entry(win)
        volume_entry.pack(fill="x", padx=12)

        with self.conn.cursor() as cur:
            cur.execute("SELECT id, name FROM region ORDER BY name")
            regions = cur.fetchall()
            region_combo["values"] = [r[1] for r in regions]
            region_map = {r[1]: r[0] for r in regions}

            cur.execute("SELECT id, year FROM year ORDER BY year")
            years = cur.fetchall()
            year_combo["values"] = [str(y[1]) for y in years]
            year_map = {str(y[1]): y[0] for y in years}

            cur.execute("SELECT id, name FROM pollutant ORDER BY name")
            pollutants = cur.fetchall()
            pollutant_combo["values"] = [p[1] for p in pollutants]
            pollutant_map = {p[1]: p[0] for p in pollutants}

        if values:
            region_combo.set(values[1])
            year_combo.set(str(values[2]))
            pollutant_combo.set(values[3])
            volume_entry.insert(0, values[4])

        def save():
            try:
                region_id = region_map[region_combo.get()]
                year_id = year_map[year_combo.get()]
                pollutant_id = pollutant_map[pollutant_combo.get()]
                volume = float(volume_entry.get())

                with self.conn.cursor() as cur:
                    if values:
                        cur.execute(
                            "UPDATE emission SET region_id=%s, year_id=%s, pollutant_id=%s, volume_tons=%s WHERE id=%s",
                            (region_id, year_id, pollutant_id, volume, values[0]),
                        )
                    else:
                        cur.execute(
                            "INSERT INTO emission (region_id, year_id, pollutant_id, volume_tons) VALUES (%s,%s,%s,%s)",
                            (region_id, year_id, pollutant_id, volume),
                        )
                self.conn.commit()
                messagebox.showinfo("Успех", "Операция выполнена")
                win.destroy()
                self.load_emissions()
            except Error as e:
                self.conn.rollback()
                messagebox.showerror("Ошибка БД", str(e))

        self._btn(win, "Сохранить", save, primary=True).pack(pady=16)

    def delete_emission(self):
        selected = self.tree_emissions.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись")
            return
        if not messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
            return
        values = self.tree_emissions.item(selected[0])["values"]
        try:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM emission WHERE id=%s", (values[0],))
            self.conn.commit()
            messagebox.showinfo("Успех", "Запись удалена")
            self.load_emissions()
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка БД", str(e))

    # ============================================
    # Вкладка «Заболеваемость»
    # ============================================
    def build_morbidity_tab(self):
        top = ttk.Frame(self.tab_morbidity, padding=(10, 10, 10, 0))
        top.pack(fill="x")

        ttk.Label(top, text="Регион:").pack(side="left")
        self.morb_region = ttk.Combobox(top, width=25, state="readonly")
        self.morb_region.pack(side="left", padx=5)

        ttk.Label(top, text="Год:").pack(side="left")
        self.morb_year = ttk.Combobox(top, width=10, state="readonly")
        self.morb_year.pack(side="left", padx=5)

        ttk.Label(top, text="Класс болезней:").pack(side="left")
        self.morb_class = ttk.Combobox(top, width=35, state="readonly")
        self.morb_class.pack(side="left", padx=5)

        self._btn(top, "Обновить", self.load_morbidity, primary=True).pack(side="left", padx=5)

        self.tree_morbidity = self._make_tree(
            self.tab_morbidity,
            ("region", "year", "disease_class", "value"),
            ("Регион", "Год", "Класс болезней", "Заболеваемость на 100 000"),
            (200, 70, 300, 220),
        )

        with self.conn.cursor() as cur:
            cur.execute("SELECT name FROM region ORDER BY name")
            self.morb_region["values"] = ["Все"] + [r[0] for r in cur.fetchall()]
            self.morb_region.set("Все")

            cur.execute("SELECT year FROM year ORDER BY year")
            self.morb_year["values"] = ["Все"] + [str(r[0]) for r in cur.fetchall()]
            self.morb_year.set("Все")

            cur.execute("SELECT name FROM disease_class ORDER BY name")
            self.morb_class["values"] = ["Все"] + [r[0] for r in cur.fetchall()]
            self.morb_class.set("Все")

        self.load_morbidity()

    def load_morbidity(self):
        self._clear_tree(self.tree_morbidity)
        try:
            with self.conn.cursor() as cur:
                query = """
                    SELECT r.name, y.year, d.name, m.value
                    FROM morbidity m
                    JOIN region r ON m.region_id = r.id
                    JOIN year y ON m.year_id = y.id
                    JOIN disease_class d ON m.disease_class_id = d.id
                    WHERE 1=1
                """
                params = []
                if self.morb_region.get() and self.morb_region.get() != "Все":
                    query += " AND r.name = %s"
                    params.append(self.morb_region.get())
                if self.morb_year.get() and self.morb_year.get() != "Все":
                    query += " AND y.year = %s"
                    params.append(int(self.morb_year.get()))
                if self.morb_class.get() and self.morb_class.get() != "Все":
                    query += " AND d.name = %s"
                    params.append(self.morb_class.get())
                query += " ORDER BY r.name, y.year"
                cur.execute(query, params)
                for row in cur.fetchall():
                    self.tree_morbidity.insert("", "end", values=row)
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка", str(e))

    # ============================================
    # Вкладка «Промышленность»
    # ============================================
    def build_industry_tab(self):
        top = ttk.Frame(self.tab_industry, padding=(10, 10, 10, 0))
        top.pack(fill="x")

        ttk.Label(top, text="Отрасль:").pack(side="left")
        self.ind_activity = ttk.Combobox(top, width=45, state="readonly")
        self.ind_activity.pack(side="left", padx=5)

        ttk.Label(top, text="Год:").pack(side="left")
        self.ind_year = ttk.Combobox(top, width=10, state="readonly")
        self.ind_year.pack(side="left", padx=5)

        self._btn(top, "Обновить", self.load_industry, primary=True).pack(side="left", padx=5)

        self.tree_industry = self._make_tree(
            self.tab_industry,
            ("code", "name", "year", "index_value"),
            ("Код", "Отрасль", "Год", "Индекс"),
            (80, 400, 70, 120),
        )

        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT activity_code, activity_name FROM industry_index_rf ORDER BY activity_code")
            rows = cur.fetchall()
            self.ind_activity["values"] = ["Все"] + [f"{r[0]} — {r[1]}" for r in rows]
            self.ind_activity.set("Все")
            self.ind_activity_map = {f"{r[0]} — {r[1]}": r[0] for r in rows}

            cur.execute("SELECT year FROM year ORDER BY year")
            self.ind_year["values"] = ["Все"] + [str(r[0]) for r in cur.fetchall()]
            self.ind_year.set("Все")

        self.load_industry()

    def load_industry(self):
        self._clear_tree(self.tree_industry)
        try:
            with self.conn.cursor() as cur:
                query = """
                    SELECT i.activity_code, i.activity_name, y.year, i.index_value
                    FROM industry_index_rf i
                    JOIN year y ON i.year_id = y.id
                    WHERE 1=1
                """
                params = []
                act = self.ind_activity.get()
                if act and act != "Все":
                    code = self.ind_activity_map.get(act)
                    if code:
                        query += " AND i.activity_code = %s"
                        params.append(code)
                if self.ind_year.get() and self.ind_year.get() != "Все":
                    query += " AND y.year = %s"
                    params.append(int(self.ind_year.get()))
                query += " ORDER BY i.activity_code, y.year"
                cur.execute(query, params)
                for row in cur.fetchall():
                    self.tree_industry.insert("", "end", values=row)
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка", str(e))

    # ============================================
    # Вкладка «Рейтинг регионов»
    # ============================================
    def build_ranking_tab(self):
        top = ttk.Frame(self.tab_ranking, padding=(10, 10, 10, 0))
        top.pack(fill="x")

        ttk.Label(top, text="Год:").pack(side="left")
        self.ranking_year = ttk.Combobox(top, width=10, state="readonly")
        self.ranking_year.pack(side="left", padx=5)

        self._btn(top, "Показать рейтинг", self.load_ranking, primary=True).pack(side="left", padx=5)

        self.tree_ranking = self._make_tree(
            self.tab_ranking,
            ("rank", "region", "risk_value", "risk_category"),
            ("Место", "Регион", "Индекс риска", "Категория"),
            (70, 250, 150, 150),
        )

        with self.conn.cursor() as cur:
            cur.execute("SELECT id, year FROM year ORDER BY year")
            years = cur.fetchall()
            self.ranking_year["values"] = [str(y[1]) for y in years]
            self.ranking_year_map = {str(y[1]): y[0] for y in years}
            if years:
                self.ranking_year.set(str(years[-1][1]))

    def load_ranking(self):
        self._clear_tree(self.tree_ranking)
        year_id = self.ranking_year_map.get(self.ranking_year.get())
        if not year_id:
            return
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT * FROM get_region_ranking(%s)", (year_id,))
                for row in cur.fetchall():
                    self.tree_ranking.insert("", "end", values=row)
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка", str(e))

    # ============================================
    # Вкладка «Оценка риска»
    # ============================================
    def build_risk_tab(self):
        top = ttk.Frame(self.tab_risk, padding=(10, 10, 10, 0))
        top.pack(fill="x")

        ttk.Label(top, text="Регион:").pack(side="left")
        self.risk_region = ttk.Combobox(top, width=25, state="readonly")
        self.risk_region.pack(side="left", padx=5)

        ttk.Label(top, text="Год:").pack(side="left")
        self.risk_year = ttk.Combobox(top, width=10, state="readonly")
        self.risk_year.pack(side="left", padx=5)

        if self.current_role in ("regional_inspector", "admin_app"):
            self._btn(top, "Пересчитать риск", self.recalculate_risk, primary=True).pack(side="left", padx=5)
            self._btn(top, "Пересчитать все риски", self.recalculate_all_risks).pack(side="left", padx=5)

        self._btn(top, "Обновить", self.load_risk).pack(side="left", padx=5)

        self.tree_risk = self._make_tree(
            self.tab_risk,
            ("id", "region", "year", "risk_value", "risk_category", "calc_date"),
            ("ID", "Регион", "Год", "Индекс риска", "Категория", "Дата расчёта"),
            (60, 220, 70, 120, 120, 180),
        )

        with self.conn.cursor() as cur:
            cur.execute("SELECT id, name FROM region ORDER BY name")
            regions = cur.fetchall()
            self.risk_region["values"] = [r[1] for r in regions]
            self.risk_region_map = {r[1]: r[0] for r in regions}

            cur.execute("SELECT id, year FROM year ORDER BY year")
            years = cur.fetchall()
            self.risk_year["values"] = [str(y[1]) for y in years]
            self.risk_year_map = {str(y[1]): y[0] for y in years}

        self.load_risk()

    def load_risk(self):
        self._clear_tree(self.tree_risk)
        try:
            with self.conn.cursor() as cur:
                query = """
                    SELECT ra.id, r.name, y.year, ra.risk_value, ra.risk_category, ra.calc_date
                    FROM risk_assessment ra
                    JOIN region r ON ra.region_id = r.id
                    JOIN year y ON ra.year_id = y.id
                    WHERE 1=1
                """
                params = []
                region_name = self.risk_region.get()
                if region_name:
                    query += " AND r.name = %s"
                    params.append(region_name)
                year_str = self.risk_year.get()
                if year_str:
                    query += " AND y.year = %s"
                    params.append(int(year_str))
                query += " ORDER BY ra.risk_value DESC"
                cur.execute(query, params)
                for row in cur.fetchall():
                    self.tree_risk.insert("", "end", values=row)
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка", str(e))

    def recalculate_risk(self):
        region_id = self.risk_region_map.get(self.risk_region.get())
        year_id = self.risk_year_map.get(self.risk_year.get())
        if not region_id or not year_id:
            messagebox.showwarning("Внимание", "Выберите регион и год")
            return
        try:
            with self.conn.cursor() as cur:
                cur.execute("CALL recalculate_risk_assessment(%s, %s)", (region_id, year_id))
            self.conn.commit()
            messagebox.showinfo("Успех", "Оценка риска пересчитана")
            self.load_risk()
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка БД", str(e))

    def recalculate_all_risks(self):
        if self.current_role not in ("regional_inspector", "admin_app"):
            messagebox.showwarning("Внимание", "У вас нет прав на пересчёт")
            return
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    DO $$
                    DECLARE
                        r RECORD;
                        y RECORD;
                    BEGIN
                        FOR r IN SELECT id FROM region LOOP
                            FOR y IN SELECT id FROM year WHERE year BETWEEN 2019 AND 2023 LOOP
                                CALL recalculate_risk_assessment(r.id, y.id);
                            END LOOP;
                        END LOOP;
                    END $$;
                """)
            self.conn.commit()
            messagebox.showinfo("Успех", "Все риски пересчитаны")
            self.load_risk()
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка БД", str(e))

    # ============================================
    # Вкладка «Аудит» (только admin_app)
    # ============================================
    def build_audit_tab(self):
        self.tree_audit = self._make_tree(
            self.tab_audit,
            ("id", "table", "operation", "record_id", "old_value", "new_value", "event_time"),
            ("ID", "Таблица", "Операция", "ID записи", "Старое значение", "Новое значение", "Время"),
            (60, 150, 100, 90, 220, 220, 180),
        )
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    SELECT id, table_name, operation, record_id, old_value, new_value, event_time
                    FROM audit_log
                    ORDER BY event_time DESC
                    LIMIT 100
                """)
                for row in cur.fetchall():
                    self.tree_audit.insert("", "end", values=row)
        except Error as e:
            self.conn.rollback()
            messagebox.showerror("Ошибка", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()