# Лабораторная работа №6

## Запуск

Нужны Python 3.12+ и uv. Команды выполняются в PowerShell из папки `lab6`.

```powershell
Copy-Item .env.example .env
uv sync --locked
uv run uvicorn main:app --reload
```

Документация доступна на [Swagger UI](http://127.0.0.1:8000/docs) и [ReDoc](http://127.0.0.1:8000/redoc).

## Проверка

- `GET /info` возвращает настройки. Значение `items_per_page` из `.env` равно 20.
- `GET /items/1?q=test` возвращает товар и параметр `q`. Если товара нет, ответ 404.
- `POST /items/` создаёт товар, `PUT /items/{item_id}` обновляет его. Товары хранятся в памяти.
- Дубликат имени возвращает 409, неверные данные — 422.

[Swagger UI](screenshots/swagger.png) · [Результаты проверки](screenshots/checks.png)
