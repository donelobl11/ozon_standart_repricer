import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment

def data_send_ozon(data, names):
    import os
    x = names
    for item in data:
        del item['status']
    if not os.path.isfile(f'{x}_responce.xlsx'): 
        for item in data:
            item['dead_zone'] = False
    df = pd.DataFrame(data).rename(columns={
            'art': 'Артикул',
            'url': 'URL',
            'price-ozon': 'Цена по карте',
            'zak_price': 'Зак-комса-15%',
            'min_price': 'МРЦ',
            'ozon_target_price': 'Цена до этого',
            'new_ozon_target_price': 'Новая цена',
            'dead_zone':'В мертвой зоне',
            'target':'Цена ориентир'
        })
    file_name = f'{x}_responce.xlsx'
    df.to_excel(file_name, index=False)
    wb = load_workbook(file_name)
    ws = wb.active
    
    center_alignment = Alignment(
        horizontal='center', 
        vertical='center',    
        wrap_text=False       
    )
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
        for cell in row:
            cell.alignment = center_alignment
            
    for col in ws.columns:
        max_length = max(
            len(str(cell.value)) for cell in col
        )
        adjusted_width = (max_length + 2) * 1.2
        ws.column_dimensions[col[0].column_letter].width = adjusted_width

    wb.save(file_name)