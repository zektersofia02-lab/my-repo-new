# Web Studio — Вебзастосунок на Flask та Docker

Вебзастосунок студії веброзробки з каталогом послуг, оформленням замовлень, формою зворотного зв'язку, панеллю адміністратора, REST API з інтерактивною документацією Swagger UI та контейнеризацією через Docker Compose.

**Репозиторій проєкту:** https://github.com/zektersofia02-lab/my-repo-new

---

## Основний функціонал

* **Каталог послуг (`products`):** перегляд доступних послуг студії (веброзробка, адаптивна верстка, шаблонізація Jinja2, бази даних SQLite, деплой, UI/UX оптимізація) із вартістю та описом.
* **Замовлення (`orders`):** створення та відстеження статусів замовлень на обрані послуги.
* **Зворотний зв'язок (`feedback`):** надсилання та збереження звернень користувачів через контактну форму.
* **Користувачі та ролі (`users`):** підтримка облікових записів із розмежуванням ролей (`client`, `admin`) та адміністративного інтерфейсу (`templates/admin/`).
* **Категорії (`categories`):** довідник категорій для структуризації даних.
* **REST API та Swagger UI:** інтерактивна документація API на базі Flasgger (`/apidocs/`) та демонстраційна сторінка роботи з API (`api-demo.html`).

---

## Технологічний стек

* **Backend:** Python, Flask, Gunicorn (WSGI-сервер)
* **Frontend:** HTML5, Jinja2, Tailwind CSS
* **База даних:** SQLite (`db.sqlite`, модуль `sqlite3` з увімкненою підтримкою зовнішніх ключів `PRAGMA foreign_keys = ON`)
* **API документація:** Flasgger (Swagger UI)
* **Вебсервер / Reverse Proxy:** Nginx (`nginx:alpine`)
* **Контейнеризація:** Docker, Docker Compose (`compose.yaml`, `compose.dev.yaml`)
* **Тестування:** Pytest (`pytest.ini`, директорія `tests/`)

---

## Структура проєкту

```text
my-repo-new/
├── lab-reports/          # Звіти з виконання лабораторних робіт
├── nginx/                # Конфігурація Nginx reverse proxy (nginx.conf)
├── routes/               # Модулі маршрутизації Flask (вебсторінки та API)
├── screenshots/          # Скріншоти інтерфейсу та результатів перевірки
├── static/               # Статичні ресурси (CSS, JS, зображення)
├── templates/            # HTML-шаблони Jinja2
│   ├── admin/            # Шаблони адміністративної панелі
│   ├── about.html        # Сторінка «Про нас»
│   ├── api-demo.html     # Демонстрація роботи з REST API
│   ├── base.html         # Базовий шаблон із навігацією та футером
│   ├── contact.html      # Сторінка зворотного зв'язку
│   ├── index.html        # Головна сторінка
│   ├── orders.html       # Сторінка замовлень
│   └── services.html     # Каталог послуг
├── tests/                # Автоматизовані тести (Pytest)
├── app.py                # Точка входу Flask-застосунку
├── models.py             # Підключення до SQLite та ініціалізація таблиць БД
├── db.sqlite             # Файл локальної бази даних SQLite
├── Dockerfile            # Інструкція збірки Docker-образу застосунку
├── compose.yaml          # Конфігурація сервісів для розгортання (Nginx + Gunicorn/Flask)
├── compose.dev.yaml      # Конфігурація середовища розробки
├── .env.example          # Шаблон змінних середовища
├── pytest.ini            # Налаштування Pytest
├── requirements.txt      # Залежності Python
├── TESTING.md            # Документація з тестування проєкту
└── README.md             # Головна технічна документація проєкту
```

---

## Архітектура системи

Застосунок розгортається у вигляді багатоконтейнерного середовища Docker Compose: зовнішні HTTP-запити приймає **Nginx** (порт `80`), віддає статичні файли з `/static` і проксіює динамічні запити до **Gunicorn** (порт `5000`), який обслуговує **Flask-застосунок** та працює зі збереженою базою даних **SQLite** у Docker volume `sqlite_data`.

```mermaid
graph TB
    User[Користувач у браузері] -->|Порт 80| Nginx[Nginx Reverse Proxy<br/>nginx:alpine / nginx_proxy<br/>віддача статики /static]
    Nginx -->|HTTP запити| Gunicorn[Gunicorn WSGI<br/>контейнер flask_web<br/>порт 5000]
    Gunicorn --> FlaskApp[Flask застосунок<br/>app.py, routes/, templates/]
    FlaskApp --> Jinja[Jinja2 + Tailwind CSS<br/>вебсторінки та api-demo]
    FlaskApp --> REST[REST API та Swagger UI<br/>/apidocs/ Flasgger]
    FlaskApp --> DB[(SQLite: db.sqlite<br/>том sqlite_data:/app/data)]
```

---

## Структура бази даних

Схема бази даних описується та ініціалізується у модулі `models.py` (`init_db`) із підтримкою зовнішніх ключів (`PRAGMA foreign_keys = ON`):

```mermaid
erDiagram
    products ||--o{ orders : "product_id (FK)"

    products {
        int id PK
        string title
        real price
        text description
    }

    orders {
        int id PK
        int product_id FK
        string status
    }

    feedback {
        int id PK
        string name
        string email
        string message
    }

    users {
        int id PK
        string username UK
        string password
        string role
    }

    categories {
        int id PK
        string name UK
        text description
    }
```

### Опис таблиць
* **`products`** — каталог послуг студії (`id`, `title`, `price`, `description`).
* **`orders`** — замовлення клієнтів із прив'язкою до послуги (`id`, `product_id` → `products.id`, `status`, за замовчуванням `'Новий'`).
* **`feedback`** — повідомлення з форми зворотного зв'язку (`id`, `name`, `email`, `message`).
* **`users`** — облікові записи користувачів із унікальним логіном та роллю (`id`, `username`, `password`, `role`, за замовчуванням `'client'`).
* **`categories`** — категорії послуг (`id`, `name`, `description`).

---

## Запуск проєкту

### 1. Клонування репозиторію та налаштування змінних середовища

```bash
git clone [https://github.com/zektersofia02-lab/my-repo-new.git](https://github.com/zektersofia02-lab/my-repo-new.git)
cd my-repo-new
```

Створіть файл `.env` на основі шаблону `.env.example`:

```bash
cp .env.example .env
```
*(У Windows PowerShell можна використати `Copy-Item .env.example .env`).*

### 2. Запуск через Docker Compose (рекомендований спосіб)

```bash
docker compose up -d --build
```

Після запуску контейнерів застосунок буде доступний за адресами:
* **Вебсайт:** `http://localhost`
* **Swagger UI (документація API):** `http://localhost/apidocs/`
* **Перевірка стану (Healthcheck):** `http://localhost/health`

Зупинка контейнерів:

```bash
docker compose down
```

### 3. Локальний запуск без Docker

1. Створіть та активуйте віртуальне середовище:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate
   ```
2. Встановіть залежності:
   ```bash
   pip install -r requirements.txt
   ```
3. Запустіть застосунок:
   ```bash
   python app.py
   ```

---

## Тестування

Автоматизовані тести розташовані у директорії `tests/` і налаштовані через `pytest.ini`. Детальний опис сценаріїв перевірки наведено у файлі [`TESTING.md`](./TESTING.md).

Запуск тестів:

```bash
pytest
```

---

## Команда розробки

* **Зектер Софія** — розробка backend / архітектура проєкту
* **Шабат Анна** — розробка маршрутів / API та інтеграція
* **Косухіна Олександра** — фронтенд-шаблони / контейнеризація та деплой
* **Головачук Дарина** — QA-тестування, перевірка розгортання та технічна документація