# Лабораторная работа №7

## Запуск

Нужны Python 3.12+, uv и Redis. По умолчанию Redis доступен по адресу `127.0.0.1:6379`. Другой адрес можно задать через `REDIS_URL`.

Для локального Redis можно использовать Docker.

```bash
docker run --rm -p 127.0.0.1:6379:6379 redis:7
```

```bash
cd lab7
uv sync --locked
uv run uvicorn app.main:app --reload
```

## Проверка

Swagger UI доступен по адресу `http://127.0.0.1:8000/docs`.

- `POST /notify/email?email=test@example.com&message=Hello` сразу отвечает, имитация отправки появляется в журнале через 2 секунды.
- `POST /tasks/compute` с `{"value":21}` возвращает `{"computed":42}`. Пока идёт вычисление, сервер отвечает на другие запросы.
- `POST /tasks/process` с `{"name":"test"}` возвращает `task_id`. Задачи выполняются по очереди. Если передан `callback_url`, результат уходит на него через POST, до трёх попыток.
- `GET /tasks/{task_id}` и `ws://127.0.0.1:8000/ws/task/{task_id}` показывают статус, прогресс и результат. Записи в Redis истекают через час после последнего обновления.

[Swagger UI](screenshots/swagger.png) · [Результаты проверки](screenshots/checks.png)
