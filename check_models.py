import os
from dotenv import load_dotenv
from gigachat import GigaChat
from gigachat.models import ChatCompletionRequest, ChatMessage, ChatContentPart

load_dotenv()

creds = os.getenv("GIGACHAT_CREDENTIALS")
scope = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
test_model = "GigaChat-2"  # Берем первую доступную модель из вашего списка

print(f"Подключаемся к GigaChat API и тестируем модель: {test_model}...")
client = GigaChat(
    credentials=creds,
    scope=scope,
    verify_ssl_certs=False
)

try:
    # Запрашиваем список моделей
    models = client.get_models()
    available_models = []
    
    for m in models.data:
        print(f"✅ {m.id_}")
        available_models.append(m.id_)
    
    if not available_models:
        print("⚠️ Список моделей пуст. Проверьте права доступа в GigaChat Studio.")
    else:
        # Берем самую первую доступную модель для быстрого теста
        test_model = available_models[0]
        print(f"\n🚀 Пытаемся сделать запрос к модели: {test_model}")
        print("-" * 50)
        # Формируем правильный payload для новой версии SDK
        payload = ChatCompletionRequest(
            model=test_model,
            messages=[
                ChatMessage(
                    role="user", 
                    content=[ChatContentPart(**{"type": "text", "text": "Напиши только одно слово: Успех"})]
                )
            ]
        )
    
    # Вызываем ИМЕННО .create()
    response = client.chat.create(payload)
    
    # Извлекаем текст
    if hasattr(response, 'messages') and response.messages:
        print("\n🎉 ОТВЕТ МОДЕЛИ:", response.messages[0].content[0].text)
    elif hasattr(response, 'choices') and response.choices:
        print("\n🎉 ОТВЕТ МОДЕЛИ:", response.choices[0].message.content)
    else:
        print("\n⚠️ Не удалось распарсить ответ:", response)

except Exception as e:
    print(f"\n❌ Ошибка: {e}")