import time
import logging
from typing import Protocol
from dataclasses import dataclass

from gigachat import GigaChat
from gigachat.models import ChatCompletionRequest, ChatMessage
from gigachat.exceptions import AuthenticationError, ResponseError

import config
from prompts import build_user_prompt, SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class LLMClient(Protocol):
    """Интерфейс для клиента LLM."""
    def generate(self, dish: str, people: str, format_type: str) -> str:
        """Генерирует ответ для запроса."""
        ...


# Собственные исключения для Mock, чтобы избежать TypeError из-за сигнатур SDK
class MockAuthError(Exception): pass
class MockResponseError(Exception): pass


@dataclass
class MockClient:
    """Mock-клиент для тестирования без API."""
    
    def generate(self, dish: str, people: str, format_type: str) -> str:
        if config.MOCK_ERROR == "timeout":
            time.sleep(config.API_TIMEOUT + 1)
            raise TimeoutError("Mock timeout")
        
        if config.MOCK_ERROR == "500":
            raise MockResponseError("Mock 500 error")
        
        if config.MOCK_ERROR == "401":
            raise MockAuthError("Mock 401 error")
        
        if config.MOCK_ERROR == "empty":
            return ""
        
        # Нормальный mock-ответ
        products = [
            f"1. {dish} — основной ингредиент",
            "2. Лук репчатый — 2 шт.",
            "3. Морковь — 1 шт.",
            "4. Соль, перец — по вкусу",
            "5. Масло растительное — 2 ст.л.",
            "6. Зелень — пучок",
            "7. Вода — 1 л"
        ]
        
        response = "\n".join(products)
        
        if format_type == "Список + шаги":
            steps = [
                "\nПриготовление:",
                "1. Подготовьте ингредиенты.",
                "2. Нарежьте овощи.",
                "3. Обжарьте лук и морковь.",
                "4. Добавьте основной ингредиент.",
                "5. Залейте водой и варите 20 минут.",
                "6. Посолите, поперчите.",
                "7. Подавайте с зеленью."
            ]
            response += "\n" + "\n".join(steps)
        
        return response


@dataclass
class GigaChatClient:
    """Реальный клиент GigaChat API."""
    
    def __init__(self):
        self.client = GigaChat(
            credentials=config.GIGACHAT_CREDENTIALS,
            scope=config.GIGACHAT_SCOPE,
            model=config.GIGACHAT_MODEL,
            timeout=config.API_TIMEOUT,
            verify_ssl_certs=False
        )
    
    def generate(self, dish: str, people: str, format_type: str) -> str:
        from gigachat.models import ChatCompletionRequest, ChatMessage, ChatContentPart
        
        user_prompt = build_user_prompt(dish, people, format_type)
        
        # Трюк с **{} обходит проверку Pylance, но Pydantic принимает это корректно
        system_content = [ChatContentPart(**{"type": "text", "text": SYSTEM_PROMPT})]
        user_content = [ChatContentPart(**{"type": "text", "text": user_prompt})]
        
        # Явно указываем модель из config, чтобы избежать ошибки 404
        payload = ChatCompletionRequest(
            model=config.GIGACHAT_MODEL,
            messages=[
                ChatMessage(role="system", content=system_content),
                ChatMessage(role="user", content=user_content)
            ]
        )
        
        # Вызываем правильный метод .create()
        response = self.client.chat.create(payload)
        
        # Извлекаем текст (формат SDK 0.2.x)
        if hasattr(response, 'messages') and response.messages:
            first_message = response.messages[0]
            if first_message.content and len(first_message.content) > 0:
                return first_message.content[0].text or ""
        
        # Fallback для совместимости
        if hasattr(response, 'choices') and response.choices:
            return response.choices[0].message.content or ""
            
        return ""


def get_client() -> LLMClient:
    """Фабрика: выбирает клиента в зависимости от конфигурации."""
    if config.USE_MOCK:
        logger.info("Using MockClient")
        return MockClient()
    
    if not config.GIGACHAT_CREDENTIALS:
        logger.warning("GIGACHAT_CREDENTIALS not set, falling back to MockClient")
        return MockClient()
    
    logger.info("Using GigaChatClient")
    return GigaChatClient()


def generate_shopping_list(
    client: LLMClient,
    dish: str,
    people: str,
    format_type: str,
    max_retries: int = 1
) -> tuple[str, str | None]:
    """
    Вызывает API с обработкой ошибок и повторами.
    Returns: (response, error_message) — если ошибка, response пустой
    """
    for attempt in range(max_retries + 1):
        try:
            result = client.generate(dish, people, format_type)
            
            if not result or not result.strip():
                return "", config.MSG_EMPTY_RESPONSE
            
            return result, None
        
        # Ловим как реальные исключения SDK, так и наши Mock-исключения
        except (AuthenticationError, MockAuthError) as e:
            logger.error(f"Authentication error: {e}")
            return "", config.MSG_AUTH_ERROR
        
        except (ResponseError, MockResponseError) as e:
            logger.error(f"Response error: {e}")
            # Проверяем, является ли это 5xx ошибкой (для реального или мок-клиента)
            is_5xx = (hasattr(e, 'status_code') and getattr(e, 'status_code', 0) >= 500) or "500" in str(e)
            
            if is_5xx:
                if attempt < max_retries:
                    logger.info(f"Retrying after 5xx error (attempt {attempt + 1})")
                    time.sleep(1)
                    continue
                return "", config.MSG_SERVICE_UNAVAILABLE
            
            return "", config.MSG_GENERIC_ERROR
        
        except TimeoutError as e:
            logger.error(f"Timeout error: {e}")
            if attempt < max_retries:
                logger.info(f"Retrying after timeout (attempt {attempt + 1})")
                time.sleep(1)
                continue
            return "", config.MSG_TIMEOUT
        
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            if attempt < max_retries:
                logger.info(f"Retrying after error (attempt {attempt + 1})")
                time.sleep(1)
                continue
            return "", config.MSG_GENERIC_ERROR
    
    return "", config.MSG_GENERIC_ERROR