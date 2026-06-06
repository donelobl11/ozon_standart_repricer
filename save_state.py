import asyncio
import json
import os
import random
from playwright.async_api import async_playwright

PROFILE_PATH = "user_data/ozon_profile.json"
STATE_PATH = "user_data/ozon_auth_state.json"
os.makedirs("user_data", exist_ok=True)

# Лист юзер-агентов и viewport для случайного выбора
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
]

VIEWPORTS = [
    {"width": 1920, "height": 1080, "device_scale_factor": 1.0},
    {"width": 1536, "height": 864, "device_scale_factor": 1.0},
    {"width": 1366, "height": 768, "device_scale_factor": 1.0},
]

LAUNCH_ARGS = [
    "--disable-blink-features=AutomationControlled",
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-infobars",
]

async def login_and_save_profile():
    # Выбираем один UA и viewport
    ua = random.choice(USER_AGENTS)
    viewport = random.choice(VIEWPORTS)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            channel="chrome",
            headless=False,
            args=LAUNCH_ARGS + [
                f"--lang=ru-RU",
                f"--user-agent={ua}",
                f"--window-size={viewport['width']},{viewport['height']}",
            ],
        )

        context = await browser.new_context(
            viewport={"width": viewport["width"], "height": viewport["height"]},
            locale="ru-RU",
            timezone_id="Europe/Moscow",
        )
        page = await context.new_page()

        print("\n🟢 Открыл OZON")
        print("👉 Пройди антибот (если будет)")
        print("👉 Авторизуйся")
        print("👉 НИЧЕГО не меняй в регионе специально")

        await page.goto("https://www.ozon.ru", wait_until="load")

        input("\n🔐 Когда авторизация завершена — нажми ENTER")

        # Сохраняем state
        await context.storage_state(path=STATE_PATH)
        print(f"\n✅ Авторизационный state сохранён: {STATE_PATH}")

        # Сохраняем UA, viewport и путь к state в JSON
        profile_data = {
            "ua": ua,
            "viewport": viewport,
            "state": STATE_PATH
        }
        with open(PROFILE_PATH, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, ensure_ascii=False, indent=4)

        print(f"✅ Профиль сохранён: {PROFILE_PATH}")
        await browser.close()

# Запуск авторизации
if __name__ == "__main__":
    asyncio.run(login_and_save_profile())
