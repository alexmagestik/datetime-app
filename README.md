# datetime-app

Простое Python-приложение (Flask) с эндпоинтами `/datetime` (текущие дата и время
сервера) и `/convert` (конвертация даты и времени в произвольную timezone).

## Запуск через Docker

```bash
docker build -t datetime-app .
docker run --rm -p 8001:8001 datetime-app
```

Или через docker compose:

```bash
docker compose up --build
```

## Проверка

```bash
curl http://localhost:8001/datetime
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
`docker run -e TZ=Europe/Moscow -p 8001:8001 datetime-app`.

## Эндпоинт `/convert`

Конвертирует дату и время в указанную IANA timezone.

**Параметры запроса:**

| Параметр | Обязателен | Описание |
|---|---|---|
| `timezone` | да | целевая timezone, например `Europe/Moscow` |
| `datetime` | нет | исходные дата/время в ISO 8601; по умолчанию текущий момент |
| `from` | нет | timezone исходного значения, если в `datetime` нет смещения; по умолчанию — timezone сервера |

Примеры:

```bash
# Текущий момент в Москве
curl "http://localhost:8001/convert?timezone=Europe/Moscow"

# Конкретный момент (UTC) в Нью-Йорке
curl "http://localhost:8001/convert?timezone=America/New_York&datetime=2026-12-01T12:00:00Z"

# Время без смещения трактуется как московское
curl "http://localhost:8001/convert?timezone=Europe/Berlin&datetime=2026-12-01T12:00:00&from=Europe/Moscow"
```

Пример ответа:

```json
{
  "source": {
    "date": "2026-12-01",
    "datetime": "2026-12-01T12:00:00+00:00",
    "time": "12:00:00+00:00",
    "timestamp": 1796126400.0,
    "timezone": "UTC",
    "utc_offset": "+00:00"
  },
  "target": {
    "date": "2026-12-01",
    "datetime": "2026-12-01T07:00:00-05:00",
    "time": "07:00:00",
    "timestamp": 1796126400.0,
    "timezone": "America/New_York",
    "utc_offset": "-05:00"
  }
}
```

Ошибки возвращаются с кодом `400`

- неизвестная timezone;
- невалидный `datetime`;
- отсутствует `timezone`.

Переходы на летнее/зимнее время учитываются автоматически (используется
`zoneinfo` и база IANA из пакета `tzdata` в образе).

## Запуск без Docker

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Структура проекта

```
.
├── app.py              # Flask-приложение, эндпоинты GET /datetime и GET /convert
├── requirements.txt    # зависимости (flask, gunicorn)
├── Dockerfile          # образ python:3.12-slim + gunicorn
├── docker-compose.yml  # запуск одной командой
├── .github/
│   └── workflows/
│       └── deploy.yml  # CI/CD: сборка, push в GHCR, деплой по SSH
├── .dockerignore
├── .gitignore
├── LICENSE
└── README.md
```

## CI/CD (GitHub Actions)

Workflow [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) запускается
на каждый push в `main` и состоит из двух job'ов:

1. **Build and push image to GHCR** — собирает образ и пушит его в GitHub Container
   Registry с тегами `latest` и `<full-git-sha>` (образ:
   `ghcr.io/<owner>/<repo>`).
2. **Deploy to server over SSH** — заходит на сервер по SSH (`appleboy/ssh-action`),
   логинится в GHCR, делает `docker pull` образа с тегом коммита, перезапускает
   контейнер `datetime-app` на порту `8001` и проверяет health-check через
   `GET /datetime`.

### Необходимые секреты репозитория

`Settings → Secrets and variables → Actions`:

| Секрет | Обязателен | Описание |
|---|---|---|
| `SSH_HOST` | да | IP или домен сервера |
| `SSH_USER` | да | пользователь для SSH |
| `SSH_KEY` | да | приватный SSH-ключ (содержимое файла, без пароля) |
| `SSH_PORT` | нет | порт SSH, по умолчанию `22` |
| `SSH_HOST_FINGERPRINT` | нет | fingerprint хоста для строгой проверки |

Если `SSH_HOST`/`SSH_USER`/`SSH_KEY` не заданы, job деплоя не падает, а
пропускается с предупреждением — сборка и публикация образа при этом выполняются.

### Требования к серверу

- установлен Docker;
- пользователь имеет право работать с Docker (член группы `docker`);
- доступен `curl` (для health-check);
- порт `8001` открыт для внешних запросов.

Публикация образа использует встроенный `GITHUB_TOKEN` (права `packages: write`).
Пакет в GHCR по умолчанию приватный — деплой логинится в GHCR, поэтому это не
мешает. Если нужен публичный образ, поменяйте видимость пакета в настройках
GitHub Packages.

## Лицензия

[MIT](LICENSE) © Alex Ugarov
