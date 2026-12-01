"""Простое приложение с единственным эндпоинтом /datetime."""

import os
from datetime import datetime

from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/datetime")
def get_datetime():
    """Возвращает текущие дату и время сервера."""
    now = datetime.now().astimezone()
    return jsonify(
        {
            "datetime": now.isoformat(timespec="seconds"),
            "date": now.date().isoformat(),
            "time": now.time().isoformat(timespec="seconds"),
            "timezone": str(now.tzinfo),
            "timestamp": now.timestamp(),
        }
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
