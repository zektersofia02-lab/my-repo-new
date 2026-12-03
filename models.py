import os
import sqlite3
from flask import current_app, g


def get_db():
    if 'db' not in g:
        db_path = (
            current_app.config.get('DATABASE_PATH')
            or current_app.config.get('DATABASE')
            or os.environ.get('DATABASE_PATH', 'db.sqlite')
        )
        db_dir = os.path.dirname(db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row  # Дозволяє читати рядки як словники
        g.db.execute('PRAGMA foreign_keys = ON')  # Увімкнення зовнішніх ключів
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db(app):
    with app.app_context():
        db = get_db()

        # 1. Таблиця відгуків
        db.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL
            )
        ''')

        # 2. Таблиця товарів/послуг
        db.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                price REAL NOT NULL,
                description TEXT
            )
        ''')

        # Додаємо тестові послуги в базу, якщо їх там ще немає
        db.execute("INSERT OR IGNORE INTO products (id, title, price, description) VALUES (1, 'Веб-розробка', 5000.0, 'Розробка надійних серверних застосунків на Python із використанням Flask.');")
        db.execute("INSERT OR IGNORE INTO products (id, title, price, description) VALUES (2, 'Адаптивна верстка', 3000.0, 'Створення кросплатформових вебсторінок за допомогою Tailwind CSS.');")
        db.execute("INSERT OR IGNORE INTO products (id, title, price, description) VALUES (3, 'Шаблонізація Jinja2', 2500.0, 'Побудова динамічних та оптимізованих HTML-шаблонів з наслідуванням.');")

        # Додаткові послуги
        db.execute("INSERT OR IGNORE INTO products (id, title, price, description) VALUES (4, 'Бази даних SQLite', 4000.0, 'Проєктування реляційних баз даних, написання SQL-запитів та зв’язків.');")
        db.execute("INSERT OR IGNORE INTO products (id, title, price, description) VALUES (5, 'Деплой застосунку', 3500.0, 'Налаштування локального середовища, робота з Git та розгортання проєкту.');")
        db.execute("INSERT OR IGNORE INTO products (id, title, price, description) VALUES (6, 'UI/UX Оптимізація', 2000.0, 'Покращення інтерфейсу та адаптивності за допомогою сучасних фреймворків.');")

        # 3. Таблиця замовлень
        db.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                status TEXT DEFAULT 'Новий',
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')

        # 4. Таблиця користувачів з ролями
        db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'client'
            )
        ''')

        # 5. Таблиця категорій
        db.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT
            )
        ''')

        db.commit()