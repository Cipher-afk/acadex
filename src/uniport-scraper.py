from playwright.async_api import async_playwright,BrowserContext,Locator,TimeoutError,Page,Error as PlaywrightError
import asyncio
from tasks import scraping_tasks
from aiogram.types import Message,FSInputFile
from aiogram import Bot
from utils import UNIVERSITIES_PERMITTED
from pathlib import Path 
from scrape_jobs import BASE_DIR


async def login(university:str,context:BrowserContext,username:str,password:str,message:Message,bot:Bot):
    try:
        page = await context.new_page()
        if university in UNIVERSITIES_PERMITTED:
            await page.goto(
                UNIVERSITIES_PERMITTED[university],
                timeout=800000,
                wait_until="domcontentloaded",
            )
        else:
            await message.answer(
                f"The university {university} is unfortunately not on acadex yet 😞💔"
            )
            return
        await message.answer("🔐 Logging you in...")
        await page.fill('#pin',username)
        await page.fill("#password",password)
        await page.get_by_text("Sign In",exact=True).click()
        try:
            await message.answer("Checking credentials...")
            await page.get_by_text("Invalid username or password").wait_for(timeout=5000)
            await message.answer("❌ Name and password invalid Try again")
            return False
        except Exception as e:
            await message.anser("🏠 Credentials entered redirecting to home page..")
        card_body = page.locator("card-body").first
        welcome_message = await card_body.locator("h4.fw-medium").first.text_content()
        await message.answer(f"You are now logged in\n\n{welcome_message}")
        await page.screenshot(
            path=Path(BASE_DIR, "error-screenshot.png")
        )
        await bot.send_photo(
            chat_id=message.chat.id,
            photo=FSInputFile(
                Path(BASE_DIR, "error-screenshot.png")
            ),
        )

    except TimeoutError as e:
        pass

async def is_fee_blocked():
    pass

async def get_menu():
    pass

async def download_payment_receipts():
    pass

async def download_results():
    pass

async def get_result_summary():
    pass

async def download_courses():
    pass

async def download_biodata():
    pass

async def download_admission_forms():
    pass

async def pay_with_remita():
    pass

async def pay_fee_block():
    pass