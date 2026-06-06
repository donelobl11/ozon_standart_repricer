import asyncio
import json
import random
import os
from datetime import datetime
from colorama import Fore, init
from playwright.async_api import async_playwright

init(autoreset=True)

PROFILE_PATH = "user_data/ozon_profile.json"
os.makedirs("errors", exist_ok=True)
PARALLEL_PAGES = 5  # количество параллельных страниц

# === ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ===
async def take_error_screenshot(page, art, name_shop):
    os.makedirs(f"errors/{name_shop}", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"errors/{name_shop}/error_{art}_{timestamp}.png"
    await page.screenshot(path=path, full_page=True)

def normalize_spaces(text):
    import re
    return re.sub(r'[ \t\xa0]+', ' ', text)

# === ПРОВЕРКА ТОВАРА ===
async def get_price(page):
    try:
        price_block = await page.wait_for_selector('div[data-widget="webPrice"]', timeout=15000)
        price_text = await price_block.inner_text()
        if "c Ozon Банком" in price_text:
            price = "+" + price_text.split('₽')[0].strip().replace(' ', '').replace(' ', '')
        else:
            price = "-" + price_text.split('₽')[0].strip().replace(' ', '').replace(' ', '')
        return price
    except:
        return None

async def check_availability(page):
    try:
        out_block = await page.wait_for_selector('div[data-widget="webOutOfStock"]', timeout=3000)
        text = normalize_spaces(await out_block.inner_text())
        return text.split('\n')[0]
    except:
        return None

# === ОБРАБОТКА ОДНОГО ТОВАРА ===
async def process_single_item(page, item):
    try:
        await page.goto(item['url'], wait_until="domcontentloaded")
        await page.wait_for_timeout(random.randint(4000, 7000))

        if await check_availability(page) == 'Этот товар закончился':
            item['price-ozon'] = "endP"
            item['status'] = False
        else:
            price = await get_price(page)
            if price is None:
                await take_error_screenshot(page, item['art'], item['name_store'])
                item['price-ozon'] = "Error"
                item['status'] = False
            else:
                item['price-ozon'] = price
                item['status'] = True
        return item
    except Exception as e:
        print(Fore.RED + f"[EXC] {item['art']}: {e}")
        item['price-ozon'] = "Error"
        item['status'] = False
        return item
    finally:
        await page.close()

# === ПАРАЛЛЕЛЬНАЯ ОБРАБОТКА СПИСКА ===
async def process_items_parallel(context, items):
    semaphore = asyncio.Semaphore(PARALLEL_PAGES)

    async def worker_item(item):
        async with semaphore:
            page = await context.new_page()
            return await process_single_item(page, item)

    tasks = [worker_item(item) for item in items]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    processed_results = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            print(Fore.RED + f"[GATHER EXC] {items[i]['art']}: {result}")
            error_item = items[i].copy()
            error_item['price-ozon'] = "Gather exception"
            error_item['status'] = False
            processed_results.append(error_item)
        else:
            processed_results.append(result)

    return processed_results

# === ОСНОВНАЯ ФУНКЦИЯ ===
async def main(input_data):
    results = []
    async with async_playwright() as p:
        # Браузер оставляем без изменений
        with open(PROFILE_PATH, "r", encoding="utf-8") as f:
            profile = json.load(f)

        args = [
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-infobars",
            f"--lang=ru-RU",
            f"--user-agent={profile['ua']}",
            f"--window-size={profile['viewport']['width']},{profile['viewport']['height']}",
        ]

        browser = await p.chromium.launch(
            channel="chrome",
            headless=True,
            args=args,
            ignore_default_args=["--enable-automation"],
        )

        context = await browser.new_context(
            storage_state=profile["state"],
            viewport=profile["viewport"],
            device_scale_factor=profile["viewport"]["device_scale_factor"],
            locale="ru-RU",
            timezone_id="Europe/Moscow",
            geolocation={"latitude": 55.7558, "longitude": 37.6173, "accuracy": 50},
            permissions=["geolocation"],
            color_scheme="light",
            java_script_enabled=True,
        )

        results = await process_items_parallel(context, input_data)

        await context.close()
        await browser.close()
        print(Fore.CYAN + "[BROWSER CLOSED] Все страницы обработаны.")

    # Статистика
    ok = [i for i in results if i['status']]
    err = [i for i in results if not i['status']]
    print(Fore.GREEN + f"\n✅ Успешно: {len(ok)} шт.")
    print(Fore.RED + f"❌ Ошибок: {len(err)} шт.\n")
    return results

# === ЗАПУСК ===
if __name__ == "__main__":
    import asyncio
    test_data = [
        {"art": "1250", "url": "https://www.ozon.ru/context/detail/id/3475633601", "name_store": "KOZ"},
        {"art": "1425", "url": "https://www.ozon.ru/context/detail/id/3475633732", "name_store": "KOZ"},
    ]
    results = asyncio.run(main(test_data, "KOZ"))
    print(results)
