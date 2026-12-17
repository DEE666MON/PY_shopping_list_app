SYSTEM_PROMPT = """Ты помощник по планированию покупок. Отвечай строго на русском. 
Возвращай результат в запрошенном формате, без лишних вступлений и пояснений."""

USER_PROMPT_TEMPLATE = """Блюдо: {dish}
Количество человек: {people}
Формат ответа: {format}

{format_instructions}"""

FORMAT_INSTRUCTIONS = {
    "Список продуктов": """Верни пронумерованный список ингредиентов с примерным количеством, 
по одной строке на продукт. Только список, без шагов приготовления.""",
    
    "Список + шаги": """Сначала верни пронумерованный список ингредиентов с примерным количеством, 
по одной строке на продукт. Затем добавь раздел "Приготовление" с 5-8 короткими шагами."""
}

def build_user_prompt(dish: str, people: str, format_type: str) -> str:
    """Собирает пользовательский промпт из шаблона."""
    format_instructions = FORMAT_INSTRUCTIONS.get(
        format_type, 
        FORMAT_INSTRUCTIONS["Список продуктов"]
    )
    
    return USER_PROMPT_TEMPLATE.format(
        dish=dish,
        people=people,
        format=format_type,
        format_instructions=format_instructions
    )