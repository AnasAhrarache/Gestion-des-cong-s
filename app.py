from src.db.schema import init_db
from src.ui.menu import run_menu

def main():
    init_db()
    run_menu()

if __name__ == '__main__':
    main()