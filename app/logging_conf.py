"""Registro de eventos de seguridad: sin contraseñas, tokens, correos ni datos clínicos."""
import json
import logging
import sys
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "level": record.levelname,
            "event": record.getMessage(),
        }
        for key in ("user_id", "ip", "path", "role", "target_id"):
            if hasattr(record, key):
                entry[key] = getattr(record, key)
        return json.dumps(entry, ensure_ascii=False)


def get_security_logger():
    logger = logging.getLogger("security")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


security_log = get_security_logger()


def log_event(event, level=logging.INFO, **fields):
    security_log.log(level, event, extra=fields)
