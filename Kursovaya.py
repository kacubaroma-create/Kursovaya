import tkinter as tk
from tkinter import ttk, messagebox
from db import execute_query
import psycopg2

# ======================================================
#                    ВСПОМОГАТЕЛЬНОЕ
# ======================================================

def safe_execute(query, params=None, fetch=False, success_msg=None):
    try:
        result = execute_query(query, params, fetch=fetch)
        if success_msg:
            messagebox.showinfo("Успех", success_msg)
        return result
    except psycopg2.Error as e:
        messagebox.showerror("Ошибка БД", str(e))
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))
    return None

def check_empty(values):
    if any(not v.strip() for v in values):
        messagebox.showwarning("Ошибка ввода", "Все поля должны быть заполнены")
        return True
    return False

def only_digits(value):
    return value.isdigit() or value == ""

def only_letters(value):
    return value.replace(" ", "").isalpha() or value == ""

# ======================================================
#                    GUI
# ======================================================

root = tk.Tk()
root.title("Учет кредитов банка")
root.geometry("1200x700")
root.configure(bg="#fef6e4")

vcmd_digit = root.register(only_digits)
vcmd_alpha = root.register(only_letters)

notebook = ttk.Notebook(root)
notebook.pack(expand=True, fill="both")

# ======================================================
#                    СОТРУДНИКИ
# ======================================================

tab_emp = ttk.Frame(notebook)
notebook.add(tab_emp, text="Сотрудники")

emp_lastname = tk.Entry(tab_emp, validate="key", validatecommand=(vcmd_alpha, "%P"))
emp_name = tk.Entry(tab_emp, validate="key", validatecommand=(vcmd_alpha, "%P"))
emp_patronymic = tk.Entry(tab_emp, validate="key", validatecommand=(vcmd_alpha, "%P"))
emp_position = tk.Entry(tab_emp)
emp_delete_id = tk.Entry(tab_emp, validate="key", validatecommand=(vcmd_digit, "%P"))

for i, (lbl, ent) in enumerate([
    ("Фамилия", emp_lastname),
    ("Имя", emp_name),
    ("Отчество", emp_patronymic),
    ("Должность", emp_position),
]):
    tk.Label(tab_emp, text=lbl, bg="#fef6e4").grid(row=i, column=0, padx=10, pady=4)
    ent.grid(row=i, column=1)

def add_employee():
    values = (emp_lastname.get(), emp_name.get(), emp_patronymic.get(), emp_position.get())
    if check_empty(values):
        return
    query = """
    INSERT INTO Сотрудники_банка (Фамилия, Имя, Отчество, Должность)
    VALUES (%s, %s, %s, %s)
    """
    safe_execute(query, values, success_msg="Сотрудник добавлен")
    show_all()

def delete_employee():
    if not emp_delete_id.get().isdigit():
        messagebox.showwarning("Ошибка", "ID должен быть числом")
        return
    query = "DELETE FROM Сотрудники_банка WHERE id_сотрудника = %s"
    safe_execute(query, (emp_delete_id.get(),), success_msg="Сотрудник удалён")
    show_all()

tk.Button(tab_emp, text="Добавить", bg="#a8dadc", command=add_employee).grid(row=4, column=0, columnspan=2, pady=5)
tk.Label(tab_emp, text="ID для удаления", bg="#fef6e4").grid(row=5, column=0)
emp_delete_id.grid(row=5, column=1)
tk.Button(tab_emp, text="Удалить", bg="#ffb4a2", command=delete_employee).grid(row=6, column=0, columnspan=2, pady=5)

# ======================================================
#                    ЗАЕМЩИКИ
# ======================================================

tab_client = ttk.Frame(notebook)
notebook.add(tab_client, text="Заемщики")

client_entries = []
client_labels = [
    "Фамилия", "Имя", "Отчество", "Номер паспорта",
    "Серия паспорта", "Место выдачи", "Место работы",
    "Должность", "Стаж"
]

for i, lbl in enumerate(client_labels):
    tk.Label(tab_client, text=lbl, bg="#fef6e4").grid(row=i, column=0, pady=3)
    e = tk.Entry(tab_client)
    e.grid(row=i, column=1)
    client_entries.append(e)

(cl_lastname, cl_name, cl_patronymic, cl_pass_num, cl_pass_series,
 cl_pass_place, cl_work, cl_position, cl_exp) = client_entries

client_delete_id = tk.Entry(tab_client, validate="key", validatecommand=(vcmd_digit, "%P"))

def add_client():
    values = (
        cl_lastname.get(), cl_name.get(), cl_patronymic.get(),
        cl_pass_num.get(), cl_pass_series.get(),
        cl_pass_place.get(), cl_work.get(),
        cl_position.get(), cl_exp.get()
    )
    if check_empty(values):
        return
    query = """
    INSERT INTO Физ_лицо
    (Фамилия, Имя, Отчество, Номер_паспорта, Серия_паспорта,
     Место_выдачи_паспорта, Место_работы, Должность, Стаж_работы)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """
    safe_execute(query, values, success_msg="Заемщик добавлен")
    show_all()

def delete_client():
    if not client_delete_id.get().isdigit():
        messagebox.showwarning("Ошибка", "ID должен быть числом")
        return
    query = "DELETE FROM Физ_лицо WHERE id_заемщика = %s"
    safe_execute(query, (client_delete_id.get(),), success_msg="Заемщик удалён")
    show_all()

tk.Button(tab_client, text="Добавить", bg="#a8dadc", command=add_client).grid(row=9, column=0, columnspan=2, pady=5)
tk.Label(tab_client, text="ID для удаления", bg="#fef6e4").grid(row=10, column=0)
client_delete_id.grid(row=10, column=1)
tk.Button(tab_client, text="Удалить", bg="#ffb4a2", command=delete_client).grid(row=11, column=0, columnspan=2, pady=5)

# ======================================================
#                    ЗАЯВЛЕНИЕ
# ======================================================

tab_app = ttk.Frame(notebook)
notebook.add(tab_app, text="Заявление")

app_emp_id = tk.Entry(tab_app, validate="key", validatecommand=(vcmd_digit, "%P"))
app_client_id = tk.Entry(tab_app, validate="key", validatecommand=(vcmd_digit, "%P"))
app_amount = tk.Entry(tab_app, validate="key", validatecommand=(vcmd_digit, "%P"))

for i, (lbl, ent) in enumerate([("ID сотрудника", app_emp_id), ("ID заемщика", app_client_id), ("Сумма кредита", app_amount)]):
    tk.Label(tab_app, text=lbl, bg="#fef6e4").grid(row=i, column=0, pady=5)
    ent.grid(row=i, column=1)

def add_application():
    values = (app_emp_id.get(), app_client_id.get(), app_amount.get())
    if check_empty(values) or not all(v.isdigit() for v in values):
        messagebox.showwarning("Ошибка", "Все поля должны быть числовыми")
        return
    query = """
    INSERT INTO Заявление_на_оформление_кредита
    (id_сотрудника, id_заемщика, Размер_кредита)
    VALUES (%s, %s, %s)
    """
    safe_execute(query, values, success_msg="Заявление оформлено")
    show_all()

tk.Button(tab_app, text="Оформить", bg="#a8dadc", command=add_application).grid(row=3, column=0, columnspan=2, pady=5)

# ======================================================
#                    ДОГОВОР
# ======================================================

tab_contract = ttk.Frame(notebook)
notebook.add(tab_contract, text="Договор")

contract_app_id = tk.Entry(tab_contract, validate="key", validatecommand=(vcmd_digit, "%P"))
contract_term = tk.Entry(tab_contract, validate="key", validatecommand=(vcmd_digit, "%P"))

tk.Label(tab_contract, text="ID заявления", bg="#fef6e4").grid(row=0, column=0)
tk.Label(tab_contract, text="Срок (мес)", bg="#fef6e4").grid(row=1, column=0)
contract_app_id.grid(row=0, column=1)
contract_term.grid(row=1, column=1)

def add_contract():
    values = (contract_app_id.get(), contract_term.get())
    if check_empty(values) or not all(v.isdigit() for v in values):
        messagebox.showwarning("Ошибка", "Поля должны быть числовыми")
        return
    query = """
    INSERT INTO Договор_об_оформлении_кредита
    (id_заявления, Срок_выплат)
    VALUES (%s, %s)
    """
    safe_execute(query, values, success_msg="Договор создан")
    show_all()

tk.Button(tab_contract, text="Создать", bg="#a8dadc", command=add_contract).grid(row=2, column=0, columnspan=2, pady=5)

# ======================================================
#                    ПРОСМОТР ДАННЫХ
# ======================================================

tab_view = ttk.Frame(notebook)
notebook.add(tab_view, text="Просмотр данных")

tables = {
    "Сотрудники банка": ("Сотрудники_банка", ["id_сотрудника", "Фамилия", "Имя", "Отчество", "Должность"]),
    "Физические лица": ("Физ_лицо", ["id_заемщика", "Фамилия", "Имя", "Отчество", "Номер_паспорта", "Серия_паспорта", "Место_выдачи_паспорта", "Место_работы", "Должность", "Стаж_работы"]),
    "Заявления": ("Заявление_на_оформление_кредита", ["id_заявления", "id_сотрудника", "id_заемщика", "Размер_кредита"]),
    "Договоры": ("Договор_об_оформлении_кредита", ["id_договора", "id_заявления", "Срок_выплат"]),
    "Кредиты": ("Кредиты", [])
}

selected_table = tk.StringVar(value="Сотрудники банка")

ttk.Combobox(tab_view, values=list(tables.keys()), textvariable=selected_table, state="readonly", width=35).grid(row=0, column=0, padx=10, pady=5)
tk.Button(tab_view, text="Показать все", bg="#a8dadc", command=lambda: show_all() if selected_table.get() != "Кредиты" else show_credits()).grid(row=0, column=1, padx=5)
tk.Button(tab_view, text="Последняя запись", bg="#a8dadc", command=lambda: show_last()).grid(row=0, column=2, padx=5)
tk.Button(tab_view, text="Редактировать запись", bg="#ffb4a2", command=lambda: edit_selected_record()).grid(row=0, column=3, padx=5)

tree_frame = tk.Frame(tab_view)
tree_frame.grid(row=1, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)
tab_view.grid_rowconfigure(1, weight=1)
tab_view.grid_columnconfigure(0, weight=1)

tree = ttk.Treeview(tree_frame, show="headings")
tree.pack(side="left", fill="both", expand=True)
scroll_y = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
scroll_y.pack(side="right", fill="y")
scroll_x = ttk.Scrollbar(tab_view, orient="horizontal", command=tree.xview)
scroll_x.grid(row=2, column=0, columnspan=4, sticky="ew")
tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

# ======================================================
#               Редактирование записей
# ======================================================

def edit_employee_window(values):
    eid = values[0]

    def save():
        new_values = (e_last.get(), e_name.get(), e_pat.get(), e_pos.get())
        if check_empty(new_values):
            return
        query = """
        UPDATE Сотрудники_банка
        SET Фамилия=%s, Имя=%s, Отчество=%s, Должность=%s
        WHERE id_сотрудника=%s
        """
        safe_execute(query, new_values + (eid,), success_msg="Сотрудник обновлен")
        top.destroy()
        show_all()

    top = tk.Toplevel(root)
    top.title("Редактирование сотрудника")
    top.geometry("300x200")

    e_last = tk.Entry(top); e_last.insert(0, values[1])
    e_name = tk.Entry(top); e_name.insert(0, values[2])
    e_pat = tk.Entry(top); e_pat.insert(0, values[3])
    e_pos = tk.Entry(top); e_pos.insert(0, values[4])

    for i, (lbl, ent) in enumerate([("Фамилия", e_last), ("Имя", e_name), ("Отчество", e_pat), ("Должность", e_pos)]):
        tk.Label(top, text=lbl).grid(row=i, column=0, pady=5, padx=5)
        ent.grid(row=i, column=1, pady=5, padx=5)

    tk.Button(top, text="Сохранить", bg="#a8dadc", command=save).grid(row=4, column=0, columnspan=2, pady=10)

def edit_client_window(values):
    cid = values[0]

    def save():
        new_values = tuple(e.get() for e in entries)
        if check_empty(new_values):
            return
        query = """
        UPDATE Физ_лицо
        SET Фамилия=%s, Имя=%s, Отчество=%s, Номер_паспорта=%s, Серия_паспорта=%s,
            Место_выдачи_паспорта=%s, Место_работы=%s, Должность=%s, Стаж_работы=%s
        WHERE id_заемщика=%s
        """
        safe_execute(query, new_values + (cid,), success_msg="Заемщик обновлен")
        top.destroy()
        show_all()

    top = tk.Toplevel(root)
    top.title("Редактирование заемщика")
    top.geometry("350x400")
    entries = []
    labels = ["Фамилия", "Имя", "Отчество", "Номер паспорта", "Серия паспорта",
              "Место выдачи", "Место работы", "Должность", "Стаж"]
    for i, (lbl, val) in enumerate(zip(labels, values[1:])):
        tk.Label(top, text=lbl).grid(row=i, column=0, pady=3, padx=5)
        e = tk.Entry(top)
        e.grid(row=i, column=1, pady=3, padx=5)
        e.insert(0, val)
        entries.append(e)
    tk.Button(top, text="Сохранить", bg="#a8dadc", command=save).grid(row=len(labels), column=0, columnspan=2, pady=10)

# ======================================================
#                    Просмотр и JOIN
# ======================================================

def load_table(table, cols, last=False, join=False):
    tree.delete(*tree.get_children())
    if join and table == "Кредиты":
        query = """
        SELECT d.id_договора, s.Фамилия || ' ' || s.Имя AS Сотрудник,
               c.Фамилия || ' ' || c.Имя AS Заемщик,
               a.Размер_кредита, d.Срок_выплат
        FROM Договор_об_оформлении_кредита d
        JOIN Заявление_на_оформление_кредита a ON d.id_заявления=a.id_заявления
        JOIN Сотрудники_банка s ON a.id_сотрудника=s.id_сотрудника
        JOIN Физ_лицо c ON a.id_заемщика=c.id_заемщика
        """
        rows = safe_execute(query, fetch=True)
    else:
        query = f"SELECT {', '.join(cols)} FROM {table}"
        if last:
            query += f" ORDER BY {cols[0]} DESC LIMIT 1"
        rows = safe_execute(query, fetch=True)
    if rows:
        for row in rows:
            tree.insert("", "end", values=row)
    for col in tree["columns"]:
        tree.column(col, width=150, anchor="center")

def show_all():
    table, cols = tables[selected_table.get()]
    tree["columns"] = cols
    for col in cols:
        tree.heading(col, text=col)
    load_table(table, cols)

def show_last():
    table, cols = tables[selected_table.get()]
    tree["columns"] = cols
    for col in cols:
        tree.heading(col, text=col)
    load_table(table, cols, last=True)

def show_credits():
    tree["columns"] = ["ID договора", "Сотрудник", "Заемщик", "Сумма", "Срок"]
    for col in tree["columns"]:
        tree.heading(col, text=col)
    load_table("Кредиты", [], join=True)

def edit_selected_record():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Ошибка", "Выберите запись для редактирования")
        return
    values = tree.item(selected[0])['values']
    table_name = selected_table.get()
    if table_name == "Сотрудники банка":
        edit_employee_window(values)
    elif table_name == "Физические лица":
        edit_client_window(values)
    else:
        messagebox.showinfo("Редактирование", "Редактирование для этой таблицы пока не реализовано")

root.mainloop()
