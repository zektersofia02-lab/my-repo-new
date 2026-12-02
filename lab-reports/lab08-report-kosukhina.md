# Звіт до лабораторної роботи № 8
**Тема:** Контейнеризація вебзастосунку Flask за допомогою Docker та Docker Compose із використанням Nginx, Gunicorn та постійного сховища SQLite.

## 1. Мета роботи
Здобути практичні навички пакування вебзастосунків на Python (Flask) у Docker-контейнери, налаштування багатоетапної збірки (multi-stage build), організації взаємодії між сервісами за допомогою Docker Compose (зв'язка `Nginx` як зворотного проксі + `Gunicorn` WSGI-сервер), а також забезпечення збереження даних бази даних SQLite за допомогою томів (volumes).

## 2. Використані інструменти та технології
* **Операційна система та середовище:** Windows 11 із підсистемою WSL2, Docker Desktop.
* **Backend:** Python 3.13 (`python:3.13-slim`), фреймворк Flask, WSGI-сервер Gunicorn.
* **Web-сервер / Reverse Proxy:** Nginx (`nginx:alpine`).
* **База даних:** SQLite (зберігається у змонтованому Docker-томі за шляхом `/app/data/database.db`).

## 3. Хід виконання роботи

### 3.1. Створення багатоетапного `Dockerfile`
Для оптимізації розміру фінального образу та підвищення безпеки було використано підхід **multi-stage build**:
1. **Етап збірки (`builder`):** встановлено системні пакети (`build-essential`, `curl`), створено ізольоване віртуальне середовище `/opt/venv` та встановлено всі Python-залежності з файлу `requirements.txt` (включно з `gunicorn`). Після встановлення тимчасові компілятори та кеш `apt` було видалено.
2. **Етап виконання (`runtime`):** на базі чистого образу `python:3.13-slim` скопійовано лише готове віртуальне середовище `/opt/venv`, бінарний файл `curl` для перевірки стану контейнера та вихідний код застосунку. Створено директорію `/app/data` для бази даних та налаштовано перевірку працездатності (`HEALTHCHECK`).

```dockerfile
# Етап 1: встановлення залежностей у ізольоване віртуальне середовище
FROM python:3.13-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

COPY requirements.txt .

RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential curl && \
    python -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir --upgrade pip && \
    /opt/venv/bin/pip install --no-cache-dir -r requirements.txt && \
    apt-get purge -y --auto-remove build-essential && \
    rm -rf /var/lib/apt/lists/*


# Етап 2: фінальний полегшений образ для запуску
FROM python:3.13-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    DATABASE_PATH=/app/data/database.db

WORKDIR /app

COPY --from=builder /usr/bin/curl /usr/bin/curl
COPY --from=builder /usr/lib/*-linux-gnu /usr/lib/
COPY --from=builder /opt/venv /opt/venv

RUN mkdir -p /app/data

COPY . .

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:5000/ || exit 1

CMD ["python", "app.py"]