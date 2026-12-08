import re
from repository import add_medicine, get_all_medicines

def validate_medicine(data):
    errors = []
    if not data.get("name", "").strip(): errors.append("Наименование обязательно")
    if not re.fullmatch(r"\d{13}", data.get("barcode", "")): errors.append("Штрих-код должен содержать ровно 13 цифр")
    try:
        if float(data.get("retail_price", 0)) <= 0: errors.append("Цена должна быть больше нуля")
    except: errors.append("Цена должна быть числом")
    return errors

def create_medicine(data): return add_medicine(data)
def search_medicine(query):
    return [m for m in get_all_medicines() if query.lower() in m["name"].lower() or query == m["barcode"]]
