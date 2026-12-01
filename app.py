"""Простое приложение с эндпоинтами /datetime и /convert."""

import os
from datetime import datetime, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from flask import Flask, jsonify, request

app = Flask(__name__)


def _format_offset(moment: datetime) -> str:
    """Возвращает UTC-смещение момента в виде +HH:MM."""
    total_seconds = int(moment.utcoffset().total_seconds())
    sign = "+" if total_seconds >= 0 else "-"
    hours, remainder = divmod(abs(total_seconds), 3600)
    minutes = remainder // 60
    return f"{sign}{hours:02d}:{minutes:02d}"


def _describe(moment: datetime) -> dict:
    """Сериализует момент времени в JSON-совместимый словарь."""
    return {
        "datetime": moment.isoformat(timespec="seconds"),
        "date": moment.date().isoformat(),
        "time": moment.timetz().isoformat(timespec="seconds"),
        "timezone": str(moment.tzinfo),
        "utc_offset": _format_offset(moment),
        "timestamp": moment.timestamp(),
    }


def _parse_moment(raw: str, fallback_tz: tzinfo) -> datetime:
    """Парсит ISO 8601; «наивное» время трактуется в fallback_tz."""
    moment = datetime.fromisoformat(raw)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=fallback_tz)
    return moment


def _resolve_zone(name: str) -> ZoneInfo:
    """Возвращает ZoneInfo по IANA-имени или бросает ValueError."""
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError(f"Unknown timezone: {name!r}") from exc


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


@app.get("/convert")
def convert_datetime():
    """Конвертирует дату и время в указанную timezone.

    Параметры запроса:
      timezone  — целевая IANA timezone, обязательна (например, Europe/Moscow);
      datetime  — исходные дата/время в ISO 8601, по умолчанию текущий момент;
      from      — timezone исходного значения, если в datetime нет смещения.
    """
    tz_name = (request.args.get("timezone") or "").strip()
    if not tz_name:
        return (
            jsonify(
                error="Query parameter 'timezone' is required, "
                "e.g. /convert?timezone=Europe/Moscow"
            ),
            400,
        )

    try:
        target_tz = _resolve_zone(tz_name)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    source_tz_name = (request.args.get("from") or "").strip()
    if source_tz_name:
        try:
            source_tz = _resolve_zone(source_tz_name)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
    else:
        # Без явного 'from' «наивное» время трактуется как время сервера.
        source_tz = datetime.now().astimezone().tzinfo

    raw = (request.args.get("datetime") or "").strip()
    try:
        source_moment = _parse_moment(raw, source_tz) if raw else datetime.now(source_tz)
    except ValueError:
        return (
            jsonify(
                error="Invalid 'datetime', expected ISO 8601, "
                "e.g. 2026-12-01T12:00:00+00:00"
            ),
            400,
        )

    target_moment = source_moment.astimezone(target_tz)
    return jsonify(source=_describe(source_moment), target=_describe(target_moment))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
