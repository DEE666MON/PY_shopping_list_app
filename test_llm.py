from llm import get_client, generate_shopping_list

client = get_client()

# Тест 1: нормальный запрос
print("=== Тест 1: Нормальный запрос ===")
result, error = generate_shopping_list(client, "Борщ", "4", "Список продуктов")
if error:
    print(f"Ошибка: {error}")
else:
    print(result)

print("\n" + "="*50 + "\n")

# Тест 2: список + шаги
print("=== Тест 2: Список + шаги ===")
result, error = generate_shopping_list(client, "Паста", "2", "Список + шаги")
if error:
    print(f"Ошибка: {error}")
else:
    print(result)