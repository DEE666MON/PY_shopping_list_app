import streamlit as st
from datetime import datetime

import config
from llm import get_client, generate_shopping_list

# Инициализация session_state
if "response_cache" not in st.session_state:
    st.session_state.response_cache = {}

if "history" not in st.session_state:
    st.session_state.history = []

if "last_response" not in st.session_state:
    st.session_state.last_response = None

if "last_was_cached" not in st.session_state:
    st.session_state.last_was_cached = False


def add_to_history(dish: str, people: str, format_type: str):
    """Добавляет запрос в историю."""
    item = {
        "dish": dish,
        "people": people,
        "format": format_type,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    }
    
    # Добавляем в начало
    st.session_state.history.insert(0, item)
    
    # Ограничиваем размер
    if len(st.session_state.history) > config.MAX_HISTORY_ITEMS:
        st.session_state.history = st.session_state.history[:config.MAX_HISTORY_ITEMS]


def load_from_history(index: int):
    """Загружает значения из истории в форму."""
    item = st.session_state.history[index]
    st.session_state.dish_input = item["dish"]
    st.session_state.people_input = item["people"]
    st.session_state.format_input = item["format"]


# Sidebar
with st.sidebar:
    st.header("🛒 История запросов")
    
    if not st.session_state.history:
        st.info("История пуста")
    else:
        for idx, item in enumerate(st.session_state.history):
            if st.button(
                f"{item['dish']} ({item['people']} чел.) — {item['timestamp']}",
                key=f"history_{idx}",
                use_container_width=True
            ):
                load_from_history(idx)
                st.rerun()
    
    st.divider()
    st.caption(f"Режим: {'Mock' if config.USE_MOCK else 'GigaChat API'}")
    if config.MOCK_ERROR:
        st.warning(f"Mock error: {config.MOCK_ERROR}")

# Main content
st.title("🍳 Список покупок по блюду")
st.caption("Введите блюдо — получите список продуктов и шаги приготовления")

# Форма ввода
# 1. Инициализация значений по умолчанию (делается один раз при старте)
if "dish_input" not in st.session_state:
    st.session_state.dish_input = ""
if "people_input" not in st.session_state:
    st.session_state.people_input = "4"
if "format_input" not in st.session_state:
    st.session_state.format_input = "Список продуктов"

# 2. Виджеты используют ТОЛЬКО параметр key. 
# Streamlit сам свяжет их с st.session_state и уберет предупреждение.
st.text_area(
    "Что приготовить?",
    placeholder="Например: Борщ, Паста Карбонара, Салат Цезарь",
    height=100,
    key="dish_input"
)

col1, col2 = st.columns(2)

with col1:
    st.selectbox(
        "На сколько человек?",
        options=["1", "2", "4", "6"],
        key="people_input"  # Streamlit сам выберет "4", так как это значение в session_state
    )

with col2:
    st.selectbox(
        "Формат ответа",
        options=["Список продуктов", "Список + шаги"],
        key="format_input"
    )

if st.button("🚀 Сгенерировать список покупок", type="primary", use_container_width=True):
    # Безопасное получение строки: если вдруг dish_input = None, станет ""
    dish = str(st.session_state.get("dish_input", "")).strip()
    people = str(st.session_state.get("people_input", "4"))
    format_type = str(st.session_state.get("format_input", "Список продуктов"))
    
    # Валидация: пустой ввод
    if not dish:
        st.warning(config.MSG_EMPTY_INPUT)
        st.session_state.last_response = None
    # Валидация: слишком длинный ввод
    elif len(dish) > config.MAX_INPUT_LENGTH:
        st.warning(config.MSG_TOO_LONG)
        st.session_state.last_response = None
    else:
        # Проверяем кэш
        cache_key = (dish, people, format_type)
        
        if cache_key in st.session_state.response_cache:
            # Используем кэш
            st.session_state.last_response = st.session_state.response_cache[cache_key]
            st.session_state.last_was_cached = True
        else:
            # Вызов API
            with st.spinner("Генерирую список покупок..."):
                client = get_client()
                result, error = generate_shopping_list(client, dish, people, format_type)
                
                if error:
                    st.error(error)
                    st.session_state.last_response = None
                else:
                    # Сохраняем в кэш
                    st.session_state.response_cache[cache_key] = result
                    st.session_state.last_response = result
                    st.session_state.last_was_cached = False
                    
                    # Добавляем в историю
                    add_to_history(dish, people, format_type)

# Вывод результата
if st.session_state.last_response:
    st.divider()
    
    if st.session_state.last_was_cached:
        st.info("ℹ️ Ответ из кэша")
    
    st.subheader("Результат")
    st.markdown(st.session_state.last_response)