from services import validate_medicine, create_medicine, search_medicine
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
        print("\n===== ИС «Таблеточка» =====")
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
