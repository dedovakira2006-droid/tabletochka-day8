import os

if not os.path.exists("src"):
    os.makedirs("src")

# --- database.py ---
database_code = '''# database.py - подключение и инициализация БД
import os
import sqlite3

DB_FILE = "tabletochka.db"

def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    if os.path.exists(DB_FILE):
        return
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE users (
        id_user INTEGER PRIMARY KEY AUTOINCREMENT,
        fio TEXT NOT NULL,
        login TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    );

    CREATE TABLE supplier (
        id_supplier INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        inn TEXT NOT NULL CHECK (length(inn) = 12)
    );

    CREATE TABLE medicine (
        id_medicine INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        barcode TEXT NOT NULL UNIQUE CHECK(length(barcode) = 13),
        is_prescription INTEGER NOT NULL DEFAULT 0,
        min_stock INTEGER NOT NULL DEFAULT 5,
        retail_price REAL NOT NULL CHECK(retail_price > 0),
        id_supplier INTEGER NOT NULL,
        FOREIGN KEY (id_supplier) REFERENCES supplier(id_supplier)
    );
    """)

    # Пользователи
    cur.executemany("INSERT INTO users (fio, login, password, role) VALUES (?,?,?,?)", [
        ("Петрова Анна Сергеевна", "farm_petrova", "pharm1234", "Фармацевт"),
        ("Иванов Иван Иванович", "admin", "admin1234", "Администратор"),
        ("Сидоров Петр Петрович", "zav", "zav12345", "Заведующий аптекой"),
    ])

    # Поставщики
    cur.executemany("INSERT INTO supplier (name, inn) VALUES (?,?)", [
        ("ООО «ФармДистрибуция»", "770123456789"),
        ("АО «МедСнаб»", "770234567890"),
        ("ООО «ЗдоровьеПлюс»", "770345678901"),
        ("ООО «БиоФарм»", "770456789012"),
    ])

    # 15 препаратов
    meds = [
        ("Парацетамол 500 мг №20", "4600000000001", 0, 5, 45.00, 1),
        ("Ибупрофен 400 мг №20", "4600000000002", 0, 5, 78.50, 2),
        ("Амоксициллин 500 мг №16", "4600000000003", 1, 5, 210.00, 3),
        ("Аспирин Кардио 100 мг", "4600000000004", 0, 5, 165.00, 4),
        ("Нурофен Экспресс", "4600000000005", 0, 5, 320.00, 1),
        ("Витамин D3 2000 МЕ", "4600000000006", 0, 5, 420.00, 2),
        ("Омепразол 20 мг №28", "4600000000007", 0, 5, 135.00, 3),
        ("Лоратадин 10 мг №10", "4600000000008", 0, 5, 55.00, 4),
        ("Цитрамон П №10", "4600000000009", 0, 5, 38.00, 1),
        ("Метформин 500 мг №30", "4600000000010", 0, 5, 190.00, 2),
        ("Амброксол 30 мг №20", "4600000000011", 0, 5, 92.00, 3),
        ("Дротаверин 40 мг №20", "4600000000012", 0, 5, 68.00, 4),
        ("Эналаприл 10 мг №20", "4600000000013", 1, 10, 88.00, 1),
        ("Бисопролол 5 мг №30", "4600000000014", 1, 8, 150.00, 2),
        ("Магне B6 №50", "4600000000015", 0, 5, 350.00, 3),
    ]
    cur.executemany(
        "INSERT INTO medicine (name, barcode, is_prescription, min_stock, retail_price, id_supplier) VALUES (?,?,?,?,?,?)", meds)
    conn.commit()
    conn.close()
'''

# --- repository.py ---
repository_code = '''from database import get_conn

def authenticate(login, password):
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT role FROM users WHERE login=? AND password=?", (login, password))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None

def get_all_medicines():
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT * FROM medicine")
    rows = cur.fetchall()
    conn.close()
    return [{"id_medicine": r[0], "name": r[1], "barcode": r[2], "is_prescription": r[3], 
             "min_stock": r[4], "retail_price": r[5], "id_supplier": r[6]} for r in rows]

def get_medicine_by_id(mid):
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT * FROM medicine WHERE id_medicine=?", (mid,))
    row = cur.fetchone()
    conn.close()
    if row: return {"id_medicine": row[0], "name": row[1], "barcode": row[2], "is_prescription": row[3], 
                    "min_stock": row[4], "retail_price": row[5], "id_supplier": row[6]}
    return None

def add_medicine(data):
    conn = get_conn(); cur = conn.cursor()
    cur.execute("INSERT INTO medicine (name, barcode, is_prescription, min_stock, retail_price, id_supplier) VALUES (?,?,?,?,?,?)",
                (data["name"], data["barcode"], data["is_prescription"], data["min_stock"], data["retail_price"], data["id_supplier"]))
    mid = cur.lastrowid
    conn.commit(); conn.close()
    return mid

def update_medicine(mid, field, value):
    conn = get_conn(); cur = conn.cursor()
    cur.execute(f"UPDATE medicine SET {field}=? WHERE id_medicine=?", (value, mid))
    conn.commit(); conn.close()

def delete_medicine(mid):
    conn = get_conn(); cur = conn.cursor()
    cur.execute("DELETE FROM medicine WHERE id_medicine=?", (mid,))
    conn.commit(); conn.close()
'''

# --- services.py ---
services_code = '''import re
from repository import add_medicine, get_all_medicines

def validate_medicine(data):
    errors = []
    if not data.get("name", "").strip(): errors.append("Наименование обязательно")
    if not re.fullmatch(r"\\d{13}", data.get("barcode", "")): errors.append("Штрих-код должен содержать ровно 13 цифр")
    try:
        if float(data.get("retail_price", 0)) <= 0: errors.append("Цена должна быть больше нуля")
    except: errors.append("Цена должна быть числом")
    return errors

def create_medicine(data): return add_medicine(data)
def search_medicine(query):
    return [m for m in get_all_medicines() if query.lower() in m["name"].lower() or query == m["barcode"]]
'''

# --- ui.py ---
ui_code = '''from services import validate_medicine, create_medicine, search_medicine
from repository import get_all_medicines, get_medicine_by_id, update_medicine, delete_medicine, authenticate

def login():
    print("=== Вход в ИС «Таблеточка» ===")
    login_input = input("Логин: ").strip()
    pwd_input = input("Пароль: ").strip()
    role = authenticate(login_input, pwd_input)
    if role:
        print(f"Успешный вход. Ваша роль: {role}")
        return role
    else:
        print("Неверный логин или пароль!")
        return None

def menu(role):
    while True:
        print("\\n===== ИС «Таблеточка» =====")
        print("1. Просмотр всех препаратов")
        print("2. Поиск по названию/штрих-коду")

        # В зависимости от роли добавляем пункты
        if role in ["Администратор", "Заведующий аптекой"]:
            print("3. Добавить препарат")
            print("4. Удалить препарат")

        print("6. Выход")
        choice = input("Выбор: ").strip()

        if choice == "1":
            for m in get_all_medicines():
                print(f"{m['id_medicine']}. {m['name']} | {m['barcode']} | {m['retail_price']} ₽")
        elif choice == "2":
            q = input("Название или штрих-код: ")
            for m in search_medicine(q): print(f"{m['id_medicine']}. {m['name']} | {m['retail_price']} ₽")
        elif choice == "3" and role in ["Администратор", "Заведующий аптекой"]:
            data = {
                "name": input("Наименование: "),
                "barcode": input("Штрих-код (13 цифр): "),
                "is_prescription": int(input("Рецептурный (1/0): ") or 0),
                "min_stock": int(input("Мин. остаток: ") or 5),
                "retail_price": input("Цена: "),
                "id_supplier": 1
            }
            errors = validate_medicine(data)
            if errors:
                print("Ошибки валидации:")
                for e in errors: print(" •", e)
            else:
                mid = create_medicine(data)
                print(f"Препарат добавлен, ID = {mid}")
        elif choice == "4" and role in ["Администратор", "Заведующий аптекой"]:
            mid = int(input("ID препарата: "))
            ans = input("Вы уверены? (да/нет): ").strip().lower()
            if ans == "да":
                delete_medicine(mid)
                print("Удалено.")
        elif choice == "6":
            print("Выход.")
            break
        else:
            print("Неверный пункт или недостаточно прав.")
'''

# --- main.py ---
main_code = '''from database import init_db
from ui import login, menu

if __name__ == "__main__":
    init_db()
    role = None
    while not role:
        role = login()
    menu(role)
'''

files = {
    "database.py": database_code,
    "repository.py": repository_code,
    "services.py": services_code,
    "ui.py": ui_code,
    "main.py": main_code,
}
# Записываем (models.py и utils.py оставим пустыми, они не нужны)
files["models.py"] = "# models.py - структуры данных\\npass"
files["utils.py"] = "# utils.py - вспомогательные функции\\npass"

for filename, code in files.items():
    with open(os.path.join("src", filename), "w", encoding="utf-8") as f:
        f.write(code)

print("✅ Готово! Модули обновлены, добавлен вход по логину/паролю и роли.")