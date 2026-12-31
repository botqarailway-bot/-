
import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.types import BotCommand

from config import BOT_TOKEN, ADMIN_ID
from database import init_db
from handlers import user_router, admin_router


async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN Railway Variables ішіне енгізілмеген!")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        stream=sys.stdout,
    )

    await init_db()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML
        ),
    )

    dp = Dispatcher()

    dp.include_router(admin_router)
    dp.include_router(user_router)

    await bot.set_my_commands([
        BotCommand(command="start", description="Ботты іске қосу"),
    ])

    try:
        logging.info("Бот іске қосылуда...")
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types(),
        )
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
