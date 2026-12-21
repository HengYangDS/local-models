"""The screen surface: log records on standard error, configured once for `local_models`.

The Screen Surface contract sends diagnostics that are not a result to standard error through
the language's structured logger, configured once in the repository's presentation module. This
module is that place for the package and its measurement scripts: `event` writes a named record
with structured fields, and `info`, `warn`, `error` and `debug` write a message. Each record is
one JSON object per line when standard error is not a terminal (`LOG_FORMAT=human` overrides)
and a human-readable line when it is (`LOG_FORMAT=json` overrides). `LOG_LEVEL=debug` enables
debug records; info is the default. A field named like one of the record's own keys (`time`,
`level`, `event`, `message`) is dropped, so it cannot overwrite them.
Measurement scripts import this module in their runtimes' own interpreters, so it stays standard
library only and parseable by Python 3.11.
"""

import json
import logging
import os
import sys
import time

LOGGER = "local_models"
_LEVELS = {
    "debug": logging.DEBUG,
    "info": logging.INFO,
    "warn": logging.WARNING,
    "error": logging.ERROR,
}
_configured = False


def _pair(key: str, value: object) -> str:
    if isinstance(value, bool):
        return f"{key}={json.dumps(value)}"
    if isinstance(value, (int, float)):
        return f"{key}={value}"
    if isinstance(value, str) and value and " " not in value:
        return f"{key}={value}"
    return f"{key}={json.dumps(value, ensure_ascii=False, default=str)}"


class _Stderr(logging.Handler):
    """Write each record to the current sys.stderr, as JSON lines or as a human line.

    sys.stderr is read at emit time, so a caller that replaces it (a test's capture) receives the
    records, and the format and level are read per record from LOG_FORMAT and LOG_LEVEL.
    """

    def emit(self, record: logging.LogRecord) -> None:
        threshold = _LEVELS.get(os.environ.get("LOG_LEVEL", "info").lower(), logging.INFO)
        if record.levelno < threshold:
            return
        level = record.levelname.lower()
        if level == "warning":
            level = "warn"
        name = getattr(record, "event", None)
        fields = getattr(record, "fields", {})
        fmt = os.environ.get("LOG_FORMAT")
        if fmt not in ("human", "json"):
            fmt = "human" if sys.stderr.isatty() else "json"
        if fmt == "json":
            body = {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "level": level}
            body["event" if name is not None else "message"] = (
                name if name is not None else record.getMessage()
            )
            body.update({key: value for key, value in fields.items() if key not in body})
            line = json.dumps(body, ensure_ascii=False, default=str)
        else:
            text = name if name is not None else record.getMessage()
            if fields:
                text = " ".join([text, *(_pair(key, value) for key, value in fields.items())])
            line = text if level == "info" else f"{level}: {text}"
        stream = sys.stderr
        stream.write(line + "\n")
        stream.flush()


def _logger() -> logging.Logger:
    global _configured
    logger = logging.getLogger(LOGGER)
    if not _configured:
        logger.addHandler(_Stderr())
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
        _configured = True
    return logger


def _log(level: int, text: str, name: str | None = None, fields: dict | None = None) -> None:
    logger = _logger()
    record = logger.makeRecord(LOGGER, level, __name__, 0, text, (), None)
    record.event = name
    record.fields = fields or {}
    logger.handle(record)


def event(name: str, /, **fields: object) -> None:
    """Log a named record with its structured fields at the info level."""
    _log(logging.INFO, name, name=name, fields=fields)


def info(message: str) -> None:
    _log(logging.INFO, message)


def warn(message: str) -> None:
    _log(logging.WARNING, message)


def error(message: str) -> None:
    _log(logging.ERROR, message)


def debug(message: str) -> None:
    _log(logging.DEBUG, message)
