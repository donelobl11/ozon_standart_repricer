import pandas as pd
import re

def normalize_col(col: str) -> str:
    """Нормализует имя столбца:
    - приводит к нижнему регистру
    - удаляет пробелы, дефисы и подчёркивания
    - обрезает лишние пробелы по краям

    Args:
        col (str): исходное имя колонки.

    Returns:
        str: нормализованное имя колонки.
    """
    return re.sub(r'[\s\-_]+', '', col.strip().lower())


def load_api_keys_from_excel(file_path: str):
    """Загружает API-ключи из Excel-файла и возвращает список словарей.

    Функция ожидает, что в файле присутствуют колонки с именами:
        - Client-Id  (в любом формате: client id, client-id, CLIENT_ID и т.д.)
        - Api-Key
        - Name

    Имена колонок приводятся к нормализованному виду (регистр, пробелы,
    дефисы и подчёркивания игнорируются), чтобы упростить обработку.

    Пример структуры данных:
        [
            {
                "name": "SomeName",
                "client_id": "123",
                "api_key": "abcdef"
            },
            ...
        ]

    Args:
        file_path (str): путь к Excel-файлу (.xlsx).

    Returns:
        list[dict]: список словарей с ключами:
            - "name"
            - "client_id"
            - "api_key"

    Raises:
        ValueError: если в файле отсутствуют заголовки (Pandas читает колонки как числа).
        KeyError: если отсутствует один из обязательных столбцов.
    """
    df = pd.read_excel(file_path)

    # Проверка: если заголовки не строки → Excel без headers
    if all(isinstance(c, int) for c in df.columns):
        raise ValueError(
            "❌ Похоже, что в Excel нет заголовков.\n"
            "Добавь строку с заголовками: Client-Id, Api-Key, Name"
        )

    # Создаём карту нормализованных названий → оригинальные названия
    normalized_map = {normalize_col(c): c for c in df.columns}

    required_cols = {
        "clientid": None,
        "apikey": None,
        "name": None,
        "percent": None,
        "active": None,
        "minsale": None
    }

    # Находим соответствия
    for need in required_cols:
        if need in normalized_map:
            required_cols[need] = normalized_map[need]
        else:
            raise KeyError(
                f"Не найден обязательный столбец: '{need}'. "
                f"Найденные столбцы: {list(df.columns)}"
            )

    # Извлекаем данные
    api_keys_list = []

    for _, row in df.iterrows():
        client_id = str(row[required_cols["clientid"]])
        api_key = str(row[required_cols["apikey"]])
        name = str(row[required_cols["name"]])
        percent = str(row[required_cols["percent"]])
        active = str(row[required_cols["active"]])
        minsale = str(row[required_cols["minsale"]])
        if active == "True":
            api_keys_list.append({
                'name': name,
                'client_id': client_id,
                'api_key': api_key,
                'percent': percent,
                'minsale': minsale,
            })

    return api_keys_list

