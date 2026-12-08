# database.py - подключение и инициализация БД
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
