import os
from dotenv import load_dotenv

load_dotenv()

# API settings
GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS", "")
GIGACHAT_SCOPE = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
GIGACHAT_MODEL = os.getenv("GIGACHAT_MODEL", "GigaChat")

# Switches
USE_MOCK = os.getenv("USE_MOCK", "1").lower() in ("1", "true", "yes")
MOCK_ERROR = os.getenv("MOCK_ERROR", "")

# Limits
MAX_INPUT_LENGTH = int(os.getenv("MAX_INPUT_LENGTH", "500"))
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))

# UI messages
MSG_EMPTY_INPUT = "Напишите, что хотите приготовить."
MSG_TOO_LONG = "Слишком длинный текст — сократите или разбейте на части."
MSG_AUTH_ERROR = "Не настроен доступ к сервису."
MSG_SERVICE_UNAVAILABLE = "Сервис временно недоступен. Попробуйте позже."
MSG_TIMEOUT = "Не удалось получить ответ. Попробуйте ещё раз."
MSG_EMPTY_RESPONSE = "Пустой ответ модели. Попробуйте переформулировать вопрос."
MSG_GENERIC_ERROR = "Произошла ошибка. Попробуйте позже."

# Cache and history
MAX_HISTORY_ITEMS = 10