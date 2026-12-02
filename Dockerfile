# Етап 1: встановлення залежностей у ізольоване віртуальне середовище
FROM python:3.13-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

# Спочатку копіюємо лише requirements.txt — для ефективного кешування шарів
COPY requirements.txt .

# Якщо для окремих пакетів потрібні компілятори/системні бібліотеки,
# встановлюємо їх та одразу чистимо кеш apt у межах одного RUN-шару:
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential && \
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

# Копіюємо готове віртуальне середовище з етапу збірки
COPY --from=builder /opt/venv /opt/venv

# Створюємо директорію під базу даних заздалегідь
RUN mkdir -p /app/data

# Копіюємо код застосунку (з урахуванням .dockerignore)
COPY . .

EXPOSE 5000

# Перевірка працездатності через Python (у slim-образі зазвичай немає curl/wget)
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# Команда запуску (за потреби Учасник 3 може перевизначити її в compose.yaml на gunicorn)
CMD ["python", "app.py"]