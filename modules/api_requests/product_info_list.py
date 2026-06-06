import requests


def req_ozon_info(access_keys, data):
    name = access_keys["name"]
    headers = {
        "Client-Id": access_keys["client_id"],
        'Api-Key': access_keys["api_key"]
    }

    data_article = []
    for item in data:
        data_article.append(item["art"])

    result_items = []  # Здесь будем накапливать результаты всех запросов 
    # Разбиваем на части по 500 элементов
    chunk_size = 500
    for i in range(0, len(data_article), chunk_size):
        chunk = data_article[i:i + chunk_size]
        data_for_post = {
            "offer_id": chunk
        }
        product_info = 'https://api-seller.ozon.ru/v3/product/info/list'
        res = requests.post(product_info, headers=headers, json=data_for_post).json()
        try:
            result_items.extend(res['items'])  # Добавляем результаты частичного запроса
        except KeyError:
            print(f'Ошибка {res} --- {name}')
            raise ValueError
        
    return result_items



import json
import copy

def sort_responce_remove_req(data_request, data_response, name):
    """
    Сопоставляет данные запроса с ответом, удаляет отсутствующие элементы и сортирует response.
    
    Args:
        data_request (list[dict]): список словарей с товарами, каждый словарь содержит:
            'art', 'zak_price', 'min_price', 'region_mode'
        data_response (list[dict]): список словарей с ответом от API, каждый содержит 'offer_id'
        name (str): имя для отчётов
    
    Returns:
        list[dict]: финальный отсортированный список элементов, доступных для продажи
    """
    data_request_copy = copy.deepcopy(data_request)
    
    # Список всех offer_id из ответа
    response_offer_ids = {item['offer_id'] for item in data_response}

    # Определяем элементы, которых нет в ответе
    removed_keys = [
        {"key": item['art'], "message": "Не пришел ответ с озона"} 
        for item in data_request_copy
        if item['art'] not in response_offer_ids
    ]

    # Фильтруем data_request, оставляя только существующие
    filtered_request = [item for item in data_request_copy if item['art'] in response_offer_ids]

    # Словарь для быстрой сортировки
    response_dict = {item['offer_id']: item for item in data_response}

    # Сортируем response в порядке идентификаторов из filtered_request
    sorted_response = [response_dict[item['art']] for item in filtered_request if item['art'] in response_dict]

    # Сохраняем первый JSON
    with open(f'#reports/{name}1.json', 'w', encoding='utf-8') as f:
        json.dump(sorted_response, f, ensure_ascii=False, indent=4)

    # Финальная фильтрация: только продающиеся и с наличием на складе
    final_sort = [
        item for item in sorted_response
        if item['statuses']['status_name'] == 'Продается' and item['stocks']['has_stock'] == True
    ]

    # Сохраняем второй JSON
    with open(f'#reports/{name}2.json', 'w', encoding='utf-8') as f:
        json.dump(final_sort, f, ensure_ascii=False, indent=4)

    return final_sort


def sort_responce(data_request, data_response):
    """
    Сортирует data_response в порядке идентификаторов из data_request и фильтрует по статусу и наличию.
    
    Args:
        data_request (list[dict]): список словарей с товарами
        data_response (list[dict]): список словарей с ответом API
    
    Returns:
        list[dict]: финальный отсортированный список элементов
    """
    # Словарь для быстрой сортировки
    response_dict = {item['offer_id']: item for item in data_response}

    # Сортировка по порядку data_request
    sorted_response = [response_dict[item['art']] for item in data_request if item['art'] in response_dict]

    # Финальная фильтрация: только "price_sent" и с наличием на складе
    final_sort = [
        item for item in sorted_response
        if item['statuses']['status'] == 'price_sent' and item['stocks']['has_stock'] == True
    ]

    return final_sort



def check_comissions(req_result, access_keys, loaded_data, max_attempts=6):
    """
    Проверяет наличие комиссий на товары и при необходимости повторно запрашивает данные.

    Args:
        req_result (list[dict]): результат запроса с Ozon
        access_keys (dict): словарь с ключами доступа
        loaded_data (list[dict]): список товаров
        max_attempts (int): максимальное количество повторных запросов

    Returns:
        list[dict]: обновленный req_result с полной информацией о комиссиях

    Raises:
        ValueError: если не удалось получить комиссии после max_attempts
        TypeError: если получены данные неправильного типа
    """
    flag = True
    count = 0
    
    # Проверка типа входных данных
    if not isinstance(req_result, list):
        raise TypeError(f"req_result должен быть списком, получен: {type(req_result)}")
    
    if not req_result:
        print("Предупреждение: req_result пустой список")
        return req_result

    while flag and count < max_attempts:
        # Отладочная информация о структуре данных

        
        try:
            has_incomplete_commissions = False
            
            # Проверяем комиссии для каждого товара
            for item in req_result:
                # Проверяем тип элемента
                if not isinstance(item, dict):
                    print(f"Предупреждение: элемент не является словарем, тип: {type(item)}")
                    print(f"Содержимое элемента: {item}")
                    # Пытаемся восстановить данные или пропустить некорректный элемент
                    continue
                
                # Безопасное получение commissions
                commissions = item.get('commissions')
                if commissions is None:
                    # Если ключ 'commissions' отсутствует
                    print(f"Предупреждение: у элемента с offer_id={item.get('offer_id', 'неизвестен')} нет ключа 'commissions'")
                    has_incomplete_commissions = True
                    break
                elif not isinstance(commissions, list):
                    print(f"Предупреждение: commissions не является списком, тип: {type(commissions)}")
                    has_incomplete_commissions = True
                    break
                elif len(commissions) <= 3:
                    has_incomplete_commissions = True
                    break
            
            # Если нет товаров с неполной информацией, выходим из цикла
            if not has_incomplete_commissions:
                flag = False
                break
            
            # Если есть товары без полной информации, делаем повторный запрос
            if has_incomplete_commissions:
                print(f"Попытка {count + 1}: неполные данные о комиссиях, отправляем повторный запрос")
                
                # Получаем новые данные
                new_req_result = req_ozon_info(access_keys, loaded_data)
                
                # Проверяем тип полученных данных
                if not isinstance(new_req_result, list):
                    print(f"Ошибка: req_ozon_info вернул не список, а {type(new_req_result)}")
                    count += 1
                    continue
                
                # Сортируем данные
                req_result = sort_responce_remove_req(
                    loaded_data, new_req_result, name=access_keys['name']
                )
                
                # Проверяем результат сортировки
                if not isinstance(req_result, list):
                    print(f"Ошибка: sort_responce_remove_req вернул не список, а {type(req_result)}")
                    count += 1
                    continue
                
                if not req_result:
                    print("Предупреждение: после сортировки получен пустой список")
                
                print(f'Пришлось отправить еще раз так как не пришли комиссии на товары')
        
        except Exception as e:
            print(f"Ошибка при проверке комиссий: {type(e).__name__}: {e}")
            # В случае ошибки делаем еще одну попытку
            flag = True
        
        count += 1
    
    if count >= max_attempts:
        error_msg = f'Было {max_attempts} попыток получить комиссии на товары, но все тщетно'
        print(error_msg)
        
        # Собираем информацию о проблемных элементах
        problem_items = []
        for i, item in enumerate(req_result[:5]):  # Показываем только первые 5 проблемных элементов
            if not isinstance(item, dict):
                problem_items.append(f"Элемент {i}: не словарь ({type(item)})")
            elif 'commissions' not in item:
                problem_items.append(f"Элемент {i}: отсутствует ключ 'commissions'")
            elif not isinstance(item.get('commissions'), list):
                problem_items.append(f"Элемент {i}: commissions не список ({type(item.get('commissions'))})")
            elif len(item.get('commissions', [])) <= 3:
                problem_items.append(f"Элемент {i}: только {len(item.get('commissions', []))} комиссий")
        
        if problem_items:
            print("Проблемные элементы:")
            for problem in problem_items:
                print(f"  - {problem}")
        
        raise ValueError('Не удалось получить комиссии на товары после максимального числа попыток')
    
    print(f"Успешно получены комиссии после {count} попыток")
    return req_result