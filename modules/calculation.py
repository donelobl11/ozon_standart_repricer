import math
import numpy as np


def is_friday_night_to_monday_morning():
    # now = datetime.now(pytz.timezone('Europe/Moscow'))
    # current_time = now.time()
    # current_weekday = now.weekday()  # 0-понедельник, 4-пятница, 6-воскресенье
    
    # # Пятница после 19:00
    # if current_weekday == 4 and current_time >= time(19, 0):
    #     return True
    
    # # Суббота (полный день)
    # if current_weekday == 5:
    #     return True
    
    # # Воскресенье (полный день)
    # if current_weekday == 6:
    #     return True
    
    # # Понедельник до 05:00
    # if current_weekday == 0 and current_time < time(5, 0):
    #     return True
    
    return False

def mode_item(item):
    mode = None
    mode_list = ['DE', 'D+', 'D-', 'po+oop-', 'po-oop+', 'poE', 'oopE', 'first']
    if 'old_ozon_price' in item:
        if item['price-ozon'] == 'Error':
            if item['old_ozon_price'] == 'Error':
                mode = 'DE'
            else:
                mode = 'poE'
        elif item['old_ozon_price'] == 'Error':
            mode = 'oopE'
        elif item['price-ozon'][0] == '+':
            if item['old_ozon_price'][0] == '+':
                mode = 'D+'
            else:
                mode = 'po+oop-'
        elif item['old_ozon_price'][0] == '+' and item['price-ozon'][0] == '-':
            mode = 'po-oop+'
        elif item['old_ozon_price'][0] == '-' and item['price-ozon'][0] == '-':
            mode = 'D-'

        if mode in mode_list:
            return mode
    
        else:
            print(f'{item["old_ozon_price"]} -------------------- {item["price-ozon"]}')
            raise ValueError
    else:
        return 'first'
def data_formatting(item, usd_rate, name, percent, minsale):
    try:
        if item['zak_price'][-1] == '$':
            if item['curse'] != "ЦБ РФ":
                usd_rate = item['curse']
            item['zak_price'] = float(item['zak_price'][:-1]) * usd_rate
            item['zak_price_plus_percent'] = math.ceil((item['zak_price'] * (percent/100+1)))
            if item['zak_price_plus_percent'] - item['zak_price'] < float(minsale):
                item['zak_price'] = math.ceil(item['zak_price'] + float(minsale) + float(item['comsa']))
            else:
                item['zak_price'] = math.ceil((item['zak_price'] * (percent/100+1)) + float(item['comsa']))
        else:
            item['zak_price'] = float(item['zak_price'])          
            item['zak_price_plus_percent'] = math.ceil((item['zak_price'] * (percent/100+1)))
            if item['zak_price_plus_percent'] - item['zak_price'] < float(minsale):
                item['zak_price'] = math.ceil(item['zak_price'] + float(minsale) + float(item['comsa']))
            else:
                item['zak_price'] = math.ceil((item['zak_price'] * (percent/100+1)) + float(item['comsa']))
    except Exception as e:
        print(f'Ошибка при форматировании {item}.')
        print(f'Место ошибки - {e}.')
        raise e
    
    return item



def main_logic(item, usd_rate, name, percent, minsale):
        percent = int(percent)
        item['dead_zone'] = False
        if item['status'] == True:
            item = data_formatting(item, usd_rate, name, percent, minsale)
            if item['price-ozon'][0] == '+':
                if is_friday_night_to_monday_morning():
                    item['new_ozon_target_price'] = item['zak_price']
                    item['target'] = 'zak'
                else:
                    dif_percent = (float(item['price-ozon'][1:])) / ((float(item['ozon_target_price']))/100)
                    x = math.ceil((float(item['min_price'])) / dif_percent * 100)
                    if item['zak_price'] > x:
                        item['new_ozon_target_price'] = item['zak_price']
                        item['target'] = 'zak'
                    elif x >= item['zak_price']:
                        item['new_ozon_target_price'] = x
                        item['target'] = 'mrc'
            elif item['price-ozon'][0] == '-':
                if is_friday_night_to_monday_morning():
                    item['new_ozon_target_price'] = item['zak_price']
                    item['target'] = 'zak'
                else:
                    dif_percent = (float(item['price-ozon'][1:])) / ((float(item['ozon_target_price']))/100)
                    x = math.ceil((float(item['min_price'])) / dif_percent * 100)
                    if item['zak_price'] > x:
                            item['new_ozon_target_price'] = item['zak_price']
                            item['target'] = 'zak'
                    elif x >= item['zak_price']:
                        item['new_ozon_target_price'] = x
                        item['target'] = 'mrc'
            else:
                item['new_ozon_target_price'] = item['ozon_target_price'] 

def calculation(data, usd_rate, name, percent, minsale, dead_zone = False):
    if is_friday_night_to_monday_morning():
        print('\033[1;92m Наступили выходные \033[0m')
    from datetime import datetime, time
    now = datetime.now().time()
    for item in data:
        try:
            val = item['min_price']
            if isinstance(val, str):
                if val.endswith('$'):
                    item['min_price'] = float(val[:-1]) * usd_rate
                elif val == 'nan':
                    item['min_price'] = 0
                else:
                    item['min_price'] = float(val)
            elif np.isnan(val):
                item['min_price'] = 0
        except (ValueError, TypeError):
            item['min_price'] = 0

        if dead_zone:
            for zone_item in dead_zone:
                if item['art'] == zone_item['art']:
                    item['dead_zone'] = zone_item['dead_zone']
                    item['old_ozon_price'] = zone_item['old_ozon_price']
                    item['older_target_price'] = zone_item['older_target_price']
                    item['old_target'] = zone_item['old_target']
            item['mode'] = mode_item(item)
            is_mode_valid = item.get('mode') in ['DE', 'po+oop-', 'po-oop+', 'poE', 'oopE', 'first']
            is_night_time = now >= time(23, 0) or now < time(1, 0)
            if is_night_time or is_mode_valid:
                    main_logic(item, usd_rate, name, percent, minsale)
            elif item['mode'] in ['D+', 'D-']:
                if item['dead_zone'] == True:
                    item['new_ozon_target_price'] = (float(item['ozon_target_price']) // 1000) * 1000
                elif item['old_target'] == 'mrc' and float(item['old_ozon_price'][1:]) < float(item['min_price']) -2 and float(item['price-ozon'][1:]) > float(item['min_price']) -2 and float(item['price-ozon'][1:]) - 10 > float(item['min_price']) - 2 and (float(item['ozon_target_price']) // 1000) - (float(item['older_target_price']) // 1000) >= 1 :
                    item['new_ozon_target_price'] = (float(item['ozon_target_price']) // 1000) * 1000
                    item['dead_zone'] = True
                else:
                    main_logic(item, usd_rate, name, percent, minsale)


        else:
            main_logic(item, usd_rate, name, percent, minsale)
    return data