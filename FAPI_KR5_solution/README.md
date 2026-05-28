# Контрольная работа №5 — FastAPI

Проект содержит:

- REST API для задач пользователя;
- авторизацию по заголовкам `X-User-Id` и `X-User-Role`;
- WebSocket-чат с комнатами;
- модульную архитектуру `app/routers`, `dependencies.py`, `schemas.py`, `storage.py`;
- Dockerfile и docker-compose.yml;
- интеграционные тесты на pytest и TestClient.

## Установка и запуск локально

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Установка зависимостей:

```bash
pip install -r requirements.txt
```

Запуск приложения:

```bash
uvicorn app.main:app --reload
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Запуск в Docker

```bash
docker compose up --build
```

Проверка health:

```bash
curl http://localhost:8000/health
```

Ожидаемый ответ в Docker:

```json
{"status":"ok","env":"docker"}
```

## Основные curl-команды

Получить список задач текущего пользователя:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Создать задачу:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{"title":"Подготовить тесты","description":"Написать тесты","status":"todo","priority":4}'
```

Изменить статус задачи:

```bash
curl -X PATCH http://localhost:8000/tasks/1/status \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{"status":"done"}'
```

Удалить задачу:

```bash
curl -X DELETE http://localhost:8000/tasks/1 -H "X-User-Id: 10"
```

Проверить текущего пользователя:

```bash
curl http://localhost:8000/users/me -H "X-User-Id: 10" -H "X-User-Role: user"
```

Получить статистику администратором:

```bash
curl http://localhost:8000/admin/stats -H "X-User-Id: 1" -H "X-User-Role: admin"
```

Удалить любую задачу администратором:

```bash
curl -X DELETE http://localhost:8000/admin/tasks/1 -H "X-User-Id: 1" -H "X-User-Role: admin"
```

Проверить список пользователей WebSocket-комнаты:

```bash
curl http://localhost:8000/rooms/python/users
```

## Тесты

Запуск всех тестов:

```bash
pytest
```

Тесты проверяют:

- создание, получение, фильтрацию, изменение и удаление задач;
- ошибки 401, 403, 404, 422;
- `/health`;
- работу зависимостей и роутеров;
- WebSocket-комнаты и рассылку сообщений.
