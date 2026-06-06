

def urls_from_sku(products_info):
    based_url = 'https://www.ozon.ru/context/detail/id/'
    urls = []
    
    for product_info in products_info:            
        try:
            urls.append({'art' : product_info['offer_id'],
                         'url' : based_url + str(product_info['sources'][0]['sku']),
                        'ozon_target_price': product_info['price'],
                        'comsa': product_info["commissions"][1]['value'] + product_info["commissions"][1]['delivery_amount'] + product_info["commissions"][1]['return_amount']
                                                 })
        except IndexError:
            urls.append({'art' : product_info['offer_id'],'url' : "Error", 'detail': product_info})
            
    
    return urls