import os
from dotenv import load_dotenv

load_dotenv()


def get_required_setting(name: str) -> str:
    value = os.getenv(name)

    if not value or not value.strip():
        raise ValueError(
            f"Missing required environment variable: {name}"
        )

    return value.strip()


def get_integer_setting(
    name: str,
    default: int,
    minimum: int = 0
) -> int:
    value = os.getenv(name, str(default))

    try:
        result = int(value)
    except ValueError as exc:
        raise ValueError(
            f"{name} must be an integer."
        ) from exc

    if result < minimum:
        raise ValueError(
            f"{name} must be at least {minimum}."
        )

    return result


GEMINI_API_KEY = get_required_setting("GEMINI_API_KEY")

GEMINI_MODEL = get_required_setting("GEMINI_MODEL")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./career_copilot.db"
)

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

MAX_FILE_SIZE_MB = get_integer_setting(
    "MAX_FILE_SIZE_MB",
    default=5,
    minimum=1
)

GEMINI_TIMEOUT = get_integer_setting(
    "GEMINI_TIMEOUT",
    default=60000,
    minimum=1000
)

GEMINI_MAX_RETRIES = get_integer_setting(
    "GEMINI_MAX_RETRIES",
    default=3,
    minimum=0
)

GEMINI_RETRY_DELAY = get_integer_setting(
    "GEMINI_RETRY_DELAY",
    default=2,
    minimum=1
)

if LOG_LEVEL not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
    raise ValueError("Invalid LOG_LEVEL configuration.")