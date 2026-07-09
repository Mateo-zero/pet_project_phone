import requests
import json
from config import headers, cookies
import os
import math
import time
from  openpyxl import  Workbook,load_workbook
import sqlite3



def get_data():


        params = {
                'categoryIds': '205',
                'offset': '0',
                'filterParams': 'WyJ0b2xrby12LW5hbGljaGlpIiwiLTEyIiwiZGEiXQ==',
                'limit': '36',
                'doTranslit': 'true',
                'context': 'v2dzaG9wX2lkZFMwMDJsY2F0ZWdvcnlfaWRzn2MyMDX/ZmNhdF9JZGMyMDX/',
             }

        if not os.path.exists('data'):
            os.mkdir('data')

        s = requests.Session()
        response = s.get('https://www.mvideo.ru/bff/products/v2/search', params=params, cookies=cookies, headers=headers).json()

        total_items = response.get('body').get('total')

        if total_items is None:
            return '[!] No items :('

        pages_count = math.ceil(total_items / 36)

        print(f'[INFO] Total positions: {total_items} | Total pages: {pages_count}')

        products_ids = {}
        products_description = {}
        products_prices = {}

        for i in range(pages_count):
            offset = f'{i * 36}'

            params = {
                'categoryIds': '205',
                'offset': offset,
                'filterParams': 'WyJ0b2xrby12LW5hbGljaGlpIiwiLTEyIiwiZGEiXQ==',
                'limit': '36',
                'doTranslit': 'true',
                'context': 'v2dzaG9wX2lkZFMwMDJsY2F0ZWdvcnlfaWRzn2MyMDX/ZmNhdF9JZGMyMDX/',
            }

            response = s.get('https://www.mvideo.ru/bff/products/v2/search', params=params, cookies=cookies,
                             headers=headers).json()

            products_ids_list = response.get('body').get('products')
            products_ids[i] = products_ids_list

            json_data = {
                        'productIds': products_ids_list,
                        'mediaTypes': [
                            'images',
                        ],
                        'category': True,
                        'status': True,
                        'brand': True,
                        'propertyTypes': [
                            'KEY',
                        ],
                        'propertiesConfig': {
                            'propertiesPortionSize': 5,
                        },
                    }

            response = s.post('https://www.mvideo.ru/bff/product-details/list', cookies=cookies, headers=headers,
                              json=json_data).json()
            products_description[i] = response

            products_ids_str = ','.join(products_ids_list)

            params = {
                'productIds': products_ids_str,
                'addBonusRubles': 'true',
                'isPromoApplied': 'true',
            }

            response = s.get('https://www.mvideo.ru/bff/products/prices', params=params, cookies=cookies,
                             headers=headers).json()
            material_prices = response.get('body').get('materialPrices')

            for item in material_prices:
                item_id = item.get('price').get('productId')
                item_base_price = item.get('price').get('basePrice')
                item_sale_price = item.get('price').get('salePrice')
                item_bonus = item.get('bonusRubles').get('total')

                products_prices[item_id] = {
                    'item_basePrice': item_base_price,
                    'item_salePrice': item_sale_price,
                    'item_bonus': item_bonus
                }

            print(f'[+] Finished {i + 1} of the {pages_count} pages')

            time.sleep(5)

        with open('data/1_product_ids.json', 'w') as file:
            json.dump(products_ids, file, indent=4, ensure_ascii=False)

        with open('data/2_product_description.json', 'w') as file:
            json.dump(products_description, file, indent=4, ensure_ascii=False)

        with open('data/3_product_prices.json', 'w') as file:
            json.dump(products_prices, file, indent=4, ensure_ascii=False)


def get_result():
    with open('data/2_product_description.json') as file:
        products_data = json.load(file)

    with open('data/3_product_prices.json') as file:
        products_prices = json.load(file)

    for items in products_data.values():
        products = items.get('body').get('products')

        for item in products:
            product_id = item.get('productId')

            if product_id in products_prices:
                prices = products_prices[product_id]

                item['item_basePrice'] = prices.get('item_basePrice')
                item['item_salePrice'] = prices.get('item_salePrice')
                item['item_bonus'] = prices.get('item_bonus')
                item['item_link'] = f'https://www.mvideo.ru/products/{item.get("nameTranslit")}-{product_id}'

    with open('data/4_result.json', 'w') as file:
        json.dump(products_data, file, indent=4, ensure_ascii=False)


###def get_tab():
    # wb = Workbook()
    # wb.create_sheet('shit')
    # default_sheet = 'Sheet'
    # if default_sheet in wb.sheetnames:
    #     sheet_to_remove = wb[default_sheet]
    #     wb.remove(sheet_to_remove)
    # shit = wb['shit']
    # shit['A1'].value = 'Id'
    # shit['B1'].value = 'Name'
    # shit['C1'].value = 'Price'
    #
    # with open('data/4_result.json') as file:
    #      data = json.load(file)
    #
    # params = {
    #     'categoryIds': '205',
    #     'offset': '0',
    #     'filterParams': 'WyJ0b2xrby12LW5hbGljaGlpIiwiLTEyIiwiZGEiXQ==',
    #     'limit': '36',
    #     'doTranslit': 'true',
    #     'context': 'v2dzaG9wX2lkZFMwMDJsY2F0ZWdvcnlfaWRzn2MyMDX/ZmNhdF9JZGMyMDX/',
    # }
    #
    # s = requests.Session()
    # response = s.get('https://www.mvideo.ru/bff/products/v2/search', params=params, cookies=cookies,
    #                  headers=headers).json()
    #
    # total_items = response.get('body').get('total')
    # total_items = math.ceil(total_items/36)
    # print(total_items)
    # item = 0
    # us = 2
    # for item in range(total_items):
    #
    #     for i in data[f"{item}"]["body"]["products"]:
    #         print(item)
    #         shit[f'A{us}'].value = i['productId']
    #         print(i['productId'])
    #         shit[f'B{us}'].value = i['name'].replace('Смартфон', '')
    #         print(i['name'].replace('Смартфон', ''))
    #         shit[f'C{us}'].value = i["item_salePrice"]
    #         print(i['item_salePrice'])
    #         print(' ')
    #         us+=1
    #
    # wb.save('/home/vboxuser/PycharmProjects/PythonProject/pet_project_phone/data/phone.xlsx')

def get_bd():
    bd = sqlite3.connect('data.db')
    sql = bd.cursor()
    sql.execute("""CREATE TABLE IF NOT EXISTS phons (
    ID INT,
    NAME TEXT,
    PRICE BIGINT
    )""")

    with open('data/4_result.json') as file:
         data = json.load(file)

    params = {
        'categoryIds': '205',
        'offset': '0',
        'filterParams': 'WyJ0b2xrby12LW5hbGljaGlpIiwiLTEyIiwiZGEiXQ==',
        'limit': '36',
        'doTranslit': 'true',
        'context': 'v2dzaG9wX2lkZFMwMDJsY2F0ZWdvcnlfaWRzn2MyMDX/ZmNhdF9JZGMyMDX/',
    }

    s = requests.Session()
    response = s.get('https://www.mvideo.ru/bff/products/v2/search', params=params, cookies=cookies,
                     headers=headers).json()

    total_items = response.get('body').get('total')
    total_items = math.ceil(total_items / 36)


    for item in range(total_items):
        for i in data[f"{item}"]["body"]["products"]:
            print(f'{i['productId']} | {i['name'].replace('Смартфон', '')} | {i["item_salePrice"]}')
            sql.execute(f"INSERT INTO phons VALUES (?, ?, ?)",(i['productId'], i['name'].replace('Смартфон', ''), i["item_salePrice"]))
            bd.commit()




    bd.commit()
    bd.close()
    print('Finish!')



def main():
    get_data()
    get_result()
    get_bd()


if __name__ == '__main__':
    main()

