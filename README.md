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

## CI/CD (GitHub Actions)

Workflow [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) запускается
на каждый push в `main` и состоит из двух job'ов:

1. **Build and push image to GHCR** — собирает образ и пушит его в GitHub Container
   Registry с тегами `latest` и `<full-git-sha>` (образ:
   `ghcr.io/<owner>/<repo>`).
2. **Deploy to server over SSH** — заходит на сервер по SSH (`appleboy/ssh-action`),
   логинится в GHCR, делает `docker pull` образа с тегом коммита, перезапускает
   контейнер `datetime-app` на порту `8000` и проверяет health-check через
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
- порт `8000` открыт для внешних запросов.

Публикация образа использует встроенный `GITHUB_TOKEN` (права `packages: write`).
Пакет в GHCR по умолчанию приватный — деплой логинится в GHCR, поэтому это не
мешает. Если нужен публичный образ, поменяйте видимость пакета в настройках
GitHub Packages.

## Лицензия

[MIT](LICENSE) © Alex Ugarov
