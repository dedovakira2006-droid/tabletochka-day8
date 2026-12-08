from database import get_conn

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
