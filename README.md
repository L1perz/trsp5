# Контрольная работа №5

Простое FastAPI-приложение для задач, WebSocket-комнат и проверки зависимостей.

## Локальный запуск

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API будет доступно по адресу:

```text
http://localhost:8000
```

Пример запроса:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

## Тесты

```bash
pytest
```

## Docker

```bash
docker compose up --build
```

Проверка:

```bash
curl http://localhost:8000/health
```
