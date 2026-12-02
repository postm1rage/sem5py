# Лабораторная работа 6 — Введение в FastAPI

## Запуск

Python 3.13, Git, uv. Из папки lab6 в PowerShell:

```powershell
Copy-Item .env.example .env
uv sync
uv run uvicorn main:app --reload
```

Документация: http://127.0.0.1:8000/docs и http://127.0.0.1:8000/redoc.

## Отчёт

Проверки выполнены HTTP-запросами к запущенному Uvicorn.

| Задание | Результат |
|---|---|
| task1 | GET /, /docs, /redoc, /openapi.json: 200 |
| task2 | GET /items/42?q=test: 200, item_id=42, q=test; без q: null |
| task3 | POST /items/: 200; без price: 422 |
| task4 | GET и POST после переноса в роутер: 200 |
| task5 | GET /info: 200, items_per_page=20 |
| task6 | GET /items/1: 200, отсутствующий товар: 404, неверные параметры и цена: 422 |
| task7 | POST и PUT: 200, дубликат имени: 409, отсутствующий товар: 404 |
| task8 | Запросы и операции логируются, проверены статусы 200, 409, 404 |
| task9 | Отчёт добавлен в Git |

Данные хранятся в памяти. Имена проверяются на уникальность без учёта регистра и крайних пробелов.
