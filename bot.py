import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties

from config import BOT_TOKEN
from database.db import init_db
from handlers import setup_routers


# Logging sozlamasi
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Bot ishga tushganda bajariladigan amallar."""
    await init_db()
    logger.info("✅ Ma'lumotlar bazasi (data/shop.db) muvaffaqiyatli ishga tushirildi!")
    logger.info("🤖 Bot polling rejimida ishlamoqda...")


async def main():
    """Botni ishga tushiruvchi asosiy asinxron funksiya."""
    if not BOT_TOKEN:
        logger.error("❌ BOT_TOKEN topilmadi! .env faylida BOT_TOKEN mavjudligini tekshiring.")
        return

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Barcha routerlarni (admin + user) Dispatcherga ulash
    dp.include_router(setup_routers())

    # Startup callback
    dp.startup.register(on_startup)

    # Botni ishga tushirish
    logger.info("🚀 Bot ishga tushirilmoqda...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
