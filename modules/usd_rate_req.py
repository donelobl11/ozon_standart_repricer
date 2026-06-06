import json
import time
import requests
from pathlib import Path

CACHE_FILE = Path("#system_data/usd_rate_cache.json")
CACHE_TTL = 2 * 60 * 60  # 2 часа в секундах

API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"  # Центральный банк РФ


def get_usd_rate():
    """
    Получает курс USD/RUB.
    Использует кэш в JSON, если с последнего запроса прошло меньше 2 часов.
    
    Returns:
        float: курс USD к RUB
    """
    now = time.time()

    # 1. Проверяем наличие кэша
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                cache_data = json.load(f)
            last_timestamp = cache_data.get("timestamp", 0)
            last_rate = cache_data.get("usd_rate")
            if last_rate is not None and (now - last_timestamp) < CACHE_TTL:
                return float(last_rate)
        except Exception:
            # Игнорируем ошибки чтения кэша
            pass

    # 2. Если кэш устарел или нет — делаем запрос
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        usd_rate = float(data["Valute"]["USD"]["Value"])
    except Exception as e:
        # Если ошибка запроса, пытаемся вернуть последний кэш (даже устаревший)
        if 'last_rate' in locals():
            return float(last_rate)
        raise RuntimeError(f"Не удалось получить курс USD: {e}")

    # 3. Сохраняем курс и временную метку в JSON
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump({"usd_rate": usd_rate, "timestamp": now}, f)
    except Exception:
        pass  # Игнорируем ошибки записи

    return usd_rate


if __name__ == "__main__":
    rate = get_usd_rate()
    print(f"Курс USD/RUB: {rate}")
