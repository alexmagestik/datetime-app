# datetime-app

Простое Python-приложение (Flask) с единственным эндпоинтом `/datetime`, который
возвращает текущие дату и время сервера.

## Запуск через Docker

```bash
docker build -t datetime-app .
docker run --rm -p 8000:8000 datetime-app
```

Или через docker compose:

```bash
docker compose up --build
```

## Проверка

```bash
curl http://localhost:8000/datetime
```

Пример ответа:

```json
{
  "date": "2026-12-01",
  "datetime": "2026-12-01T12:34:56+00:00",
  "time": "12:34:56+00:00",
  "timestamp": 1796128496.0,
  "timezone": "UTC"
}
```

Время отдаётся в часовом поясе контейнера. По умолчанию в `Dockerfile` и
`docker-compose.yml` задан `TZ=UTC`; его можно переопределить, например
`docker run -e TZ=Europe/Moscow -p 8000:8000 datetime-app`.

## Запуск без Docker

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Структура проекта

```
.
├── app.py              # Flask-приложение, эндпоинт GET /datetime
├── requirements.txt    # зависимости (flask, gunicorn)
├── Dockerfile          # образ python:3.12-slim + gunicorn
├── docker-compose.yml  # запуск одной командой
├── .dockerignore
├── .gitignore
├── LICENSE
└── README.md
```

## Лицензия

[MIT](LICENSE) © Alex Ugarov
