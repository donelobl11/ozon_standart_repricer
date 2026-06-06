from modules.loaded_data.load_access import load_api_keys_from_excel
from modules.loaded_data.load_parsing_data import load_data_from_excel
from modules.api_requests.product_info_list import req_ozon_info, sort_responce_remove_req, check_comissions
from modules.craft_urls import urls_from_sku
from modules.parser import parser
from modules.usd_rate_req import get_usd_rate
from modules.isdeadzone import isdeadzone
from modules import calculation
from modules.xlsx_data_send import data_send_ozon
from modules.form_data_for_ozon import form_data
from modules.send_new_prices import send_ozon_changes

import asyncio
import copy
import json
import os
import shutil

def clear_folder(folder_path: str):
    if not os.path.exists(folder_path):
        return  # папки нет — нечего чистить

    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)

        try:
            if os.path.isfile(item_path) or os.path.islink(item_path):
                os.unlink(item_path)          # удалить файл или ссылку
            elif os.path.isdir(item_path):
                shutil.rmtree(item_path)      # удалить папку целиком
        except Exception as e:
            print(f"Не удалось удалить {item_path}: {e}")

def main():
    clear_folder("errors")
    # Подгрузка данных для работы
    access_keys = load_api_keys_from_excel("user_data/api_keys.xlsx")
    loaded_data = load_data_from_excel("user_data/data.xlsx")
    parsing_list = []
    for item in access_keys:
        loaded_data_copy = copy.deepcopy(loaded_data)
        req_result = req_ozon_info(item, loaded_data_copy)
        req_result = sort_responce_remove_req(loaded_data_copy, req_result, name=item['name'])
        req_result = check_comissions(req_result, item, loaded_data_copy)
        urls = urls_from_sku(req_result)
        for url in urls:
            for data_item in loaded_data:
                if url['art'] == data_item['art']:
                    url['region_mode'] = data_item['region_mode']
                    url['zak_price'] = data_item['zak_price']
                    url['min_price'] = data_item['min_price']
                    url['curse'] = data_item['curse']
                    url['name_store'] = item['name']
            if url['url'] == "Error":
                continue
            elif url['region_mode']:
                continue
            elif url['region_mode'] == False:
                parsing_list.append(url)
        
    print(len(parsing_list))
    parsing_list_result = asyncio.run(parser.main(parsing_list))
    with open(f'#reports/ALL_result_standart_parser.json', 'w', encoding='utf-8') as f:
            json.dump(parsing_list_result, f, ensure_ascii=False, indent=4)
    usd_rate = get_usd_rate()
    for item in access_keys:
        item['actual_data'] = []
        for data_item in parsing_list_result:
            if data_item["name_store"] == item["name"]:
                item['actual_data'].append(data_item)

        if os.path.isfile(f'user_data/{item["name"]}_responce.xlsx'):
            dead_zone_art = isdeadzone(item['name'])
            data_send = calculation.calculation(item['actual_data'], usd_rate, item['name'], item['percent'], item['minsale'], dead_zone_art)
        else:
            data_send = calculation.calculation(item['actual_data'], usd_rate, name=item['name'], percent=item['percent'], minsale=item['minsale'])

        with open(f'#reports/{item["name"]}_sending_data.json', 'w', encoding='utf-8') as f:
                json.dump(data_send, f, ensure_ascii=False, indent=4)

        data_send_ozon(data_send, item['name'])
        post_changes = form_data(data_send)
        headers = {
                "Client-Id": item["client_id"],
                'Api-Key': item["api_key"]
            }
        responce = send_ozon_changes(headers, post_changes)
        print(f'{item["name"]} - Репрайсинг завешен - Статус код озона {responce}')


if __name__ == "__main__":
    while True:
        main()