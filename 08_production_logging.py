import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime, timezone

# ==========================================================
# Production Logging: Structured JSON Logs + Rotating File
# Real-world பயன்பாடு: print()-க்குப் பதிலாக CloudWatch, ELK,
# Datadog, Grafana Loki போன்றவற்றில் தேடக்கூடிய JSON logs எழுதுதல்
# ==========================================================


class JsonFormatter(logging.Formatter):
    """Log செய்திகளை structured JSON வடிவத்திற்கு மாற்றும் Formatter."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "order-api",
            "logger": record.name,
            "message": record.getMessage(),
        }
        # கூடுதல் context fields இருந்தால் சேர்த்தல் (எ.கா: request_id, user_id)
        for key in ("request_id", "user_id", "duration_ms"):
            if hasattr(record, key):
                log_entry[key] = getattr(record, key)

        # Exception traceback இருந்தால் JSON-க்குள் சேர்த்தல்
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, ensure_ascii=False)


def setup_logger(log_file: Path) -> logging.Logger:
    logger = logging.getLogger("fde_app")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = JsonFormatter()

    # 1. Console Handler (Docker / Kubernetes stdout logs-க்கு)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # 2. Rotating File Handler (Disk நிரம்பாமல் இருக்க max 50KB, 3 backups)
    file_handler = RotatingFileHandler(
        log_file, maxBytes=50_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


if __name__ == "__main__":
    log_path = Path("app_structured.log")
    logger = setup_logger(log_path)

    logger.info(
        "புதிய ஆர்டர் கோரிக்கை பெறப்பட்டது",
        extra={"request_id": "req-901", "user_id": 42},
    )
    logger.warning(
        "Payment gateway பதில் சற்று தாமதமாகிறது",
        extra={"request_id": "req-901", "duration_ms": 1450},
    )

    try:
        # வேண்டுமென்றே ஒரு பிழையை உருவாக்கி traceback-ஐ JSON-ல் பதிவு செய்தல்
        _ = 100 / 0
    except ZeroDivisionError:
        logger.exception(
            "விலைக் கணக்கீட்டில் எதிர்பாராத பிழை",
            extra={"request_id": "req-901", "user_id": 42},
        )

    print(f"\n--> JSON logs வெற்றிகரமாக {log_path} கோப்பிலும் சேமிக்கப்பட்டன.")
