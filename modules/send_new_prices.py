import requests
import time

def send_ozon_changes(headers, data):
    change_price_url = 'https://api-seller.ozon.ru/v1/product/import/prices'
    prices = data['prices']

    # Ограничение OZON — не более 100 позиций за запрос
    chunk_size = 100
    all_statuses = []

    for i in range(0, len(prices), chunk_size):
        chunk = prices[i:i + chunk_size]
        payload = {'prices': chunk}

        # Отправляем запрос
        req = requests.post(change_price_url, headers=headers, json=payload)
        try:
            res_json = req.json()
        except:
            print(f"Ошибка при парсинге ответа: {req.text}")
            raise

        if 'result' not in res_json:
            print(f"Ошибка OZON: {res_json} ==== {headers}")
            continue

        result_update_price = res_json['result']
        all_statuses.extend(result_update_price)

        for item in result_update_price:
            if not item.get('updated', True):
                print(item['offer_id'], item.get('errors'))

        # Небольшая пауза, чтобы не превысить rate limit
        time.sleep(0.3)

    return 200 