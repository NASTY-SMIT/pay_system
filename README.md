# pay_system

## Вариант 1: Docker Compose

```bash
cp .env.example .env
# (при необходимости отредактируй .env)
docker compose up --build
```

Приложение: http://localhost:8000  
Документация API: http://localhost:8000/docs

---

## Вариант 2: Без Docker (локально)

Требования: Python 3.11+, PostgreSQL запущен локально

```bash
# Установить зависимости
pip install -r requirements.txt

# Настроить .env (DATABASE_URL с localhost вместо db)
cp .env.example .env
# Изменить DATABASE_URL=postgresql+asyncpg://pay_user:pay_password@localhost:5432/pay_db

# Применить миграции
alembic upgrade head

# Запустить сервер
uvicorn app.main:app --reload
```

---

## Тестовые данные (созданы миграцией)

| Роль | Email | Пароль |
|---|---|---|
| Пользователь | user@example.com | userpassword123 |
| Администратор | admin@example.com | adminpassword123 |

---

## Запуск тестов

```bash
python3 -m pytest tests/ -v
```

---

## Пример webhook запроса

```bash
curl -X POST http://localhost:8000/webhook/ \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": 1,
    "amount": 100,
    "transaction_id": "5eae174f-7cd0-472c-bd36-35660f00132b",
    "user_id": 1,
    "signature": "7b47e41efe564a062029da3367bde8844bea0fb049f894687cee5d57f2858bc8"
  }'
```
