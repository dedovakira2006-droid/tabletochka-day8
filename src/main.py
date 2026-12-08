from database import init_db
from ui import login, menu

if __name__ == "__main__":
    init_db()
    role = None
    while not role:
        role = login()
    menu(role)
