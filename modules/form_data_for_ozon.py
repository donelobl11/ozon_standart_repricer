def form_data(data):
    filtered_data = [item for item in data if item.get('price-ozon') != 'Error']
    post_changes = {
        "prices": []
        }
    i = 0
    for item in filtered_data:
        try:
            dict_ch = dict(offer_id = str(item['art']), price = str(item['new_ozon_target_price']),  min_price ='0', old_price='0')
            post_changes['prices'].append(dict_ch)
        except Exception as e:
            print(f'Ошибка при формировании данных для отправки {e}')
            print(item)
    return post_changes