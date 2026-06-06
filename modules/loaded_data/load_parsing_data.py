import pandas as pd
import re
import math

def normalize_col(col: str) -> str:
    """Нормализует имя столбца:
    - приводит к нижнему регистру,
    - убирает пробелы, дефисы и подчёркивания.
    """
    return re.sub(r'[\s\-_]+', '', col.strip().lower())


def load_data_from_excel(file_path: str):
    """Загружает данные из Excel-файла и возвращает список словарей.

    Обрабатывает столбцы:
        - Артикул
        - Закупочная цена
        - Минимальная цена
        - Региональность

    region_mode конвертируется в:
        - True  для "Да"/"да"
        - False для "Нет"/"нет" или пустого значения
        - "Error" для всего остального
    """

    df = pd.read_excel(file_path)

    if all(isinstance(c, int) for c in df.columns):
        raise ValueError(
            "❌ Excel-файл не содержит заголовков.\n"
            "Добавьте строку с заголовками."
        )

    normalized_map = {normalize_col(c): c for c in df.columns}

    required_cols = {
        "артикул": None,
        "закупочнаяцена": None,
        "минимальнаяцена": None,
        "курс": None,
        "региональность": None,
    }

    for need in required_cols:
        if need in normalized_map:
            required_cols[need] = normalized_map[need]
        else:
            raise KeyError(
                f"Не найден обязательный столбец: '{need}'. "
                f"Найденные: {list(df.columns)}"
            )

    data_list = []

    for _, row in df.iterrows():
        region_raw = row[required_cols["региональность"]]
        # Обработка region_mode
        if pd.isna(region_raw) or str(region_raw).strip().lower() == "нет":
            region_mode = False
        elif str(region_raw).strip().lower() == "да":
            region_mode = True
        else:
            region_mode = "Error"

        min_price_raw = row[required_cols["минимальнаяцена"]]
        if pd.isna(min_price_raw):
            min_price = None
        else:
            min_price = min_price_raw

        curse_raw = row[required_cols["курс"]]
        if pd.isna(curse_raw):
            curse = "ЦБ РФ"
        elif isinstance(curse_raw, str) and curse_raw.strip() == "ЦБ РФ":
            curse = "ЦБ РФ"
        else:
            # Пытаемся преобразовать в число
            try:
                # Заменяем запятые на точки для корректного преобразования
                if isinstance(curse_raw, str):
                    curse_str = curse_raw.replace(',', '.').strip()
                else:
                    curse_str = str(curse_raw)
                
                curse = float(curse_str)
            except (ValueError, TypeError):
                # Если преобразование не удалось, используем значение по умолчанию
                curse = "ЦБ РФ"

        data_list.append({
            "art": str(row[required_cols["артикул"]]),
            "zak_price": str(row[required_cols["закупочнаяцена"]]),
            "min_price": min_price,
            "curse": curse,
            "region_mode": region_mode,
        })

    return data_list

