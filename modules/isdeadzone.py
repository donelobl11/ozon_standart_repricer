

def isdeadzone(name):
        import pandas as pd
        df = pd.read_excel(f'user_data/{name}_responce.xlsx')
        data_dead_zone = []
        for index, row in df.iterrows():
            articule = str(row['Артикул'])
            old_ozon_price = str(row['Цена по карте'])
            older_target_price = str(row['Цена до этого'])
            dead_zone = str(row['В мертвой зоне'])
            status = str(row['Цена ориентир'])
            data_dead_zone.append({'art': articule, 'dead_zone': dead_zone, 'old_ozon_price': old_ozon_price, 'older_target_price': older_target_price, 'old_target': status})
        return data_dead_zone