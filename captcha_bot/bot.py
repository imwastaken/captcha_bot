import asyncio
import logging
from loader import bot, dp
from handlers import routers
from handlers.inline import router as inline_router
from middlewares import SubMiddleware
from db import init_db
from utils.cache_manager import cache_filler_task, fill_captcha_cache
from config import settings

logging.basicConfig(level=logging.INFO)


async def main():
    await init_db()

    for router in routers:
        dp.include_router(router)
    dp.include_router(inline_router)

    dp.message.middleware(SubMiddleware())
    dp.callback_query.middleware(SubMiddleware())

    if settings.cache_channel_id:
        logging.info("Заполняю кеш капч...")
        asyncio.create_task(cache_filler_task(bot))
        logging.info("Кеш капч запущен")

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())