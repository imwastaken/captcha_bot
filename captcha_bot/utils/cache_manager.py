import asyncio
from aiogram.types import BufferedInputFile
from utils.captcha import generate_captcha
from db import add_captcha_to_cache, get_free_captcha_count
from config import settings

CACHE_SIZE = 150


async def fill_captcha_cache(bot):
    if not settings.cache_channel_id:
        return

    free_count = await get_free_captcha_count()
    need_to_generate = CACHE_SIZE - free_count

    if need_to_generate <= 0:
        return

    for _ in range(need_to_generate):
        try:
            captcha_bytes, captcha_text = generate_captcha()
            photo = BufferedInputFile(captcha_bytes, filename="captcha.png")

            msg = await bot.send_photo(
                chat_id=settings.cache_channel_id,
                photo=photo,
                caption=f"Ответ: {captcha_text}"
            )

            file_id = msg.photo[-1].file_id
            await add_captcha_to_cache(file_id, captcha_text)

            await asyncio.sleep(5)
        except Exception as e:
            if "retry" in str(e):
                await asyncio.sleep(60)
            print(f"Ошибка генерации капчи: {e}")
            await asyncio.sleep(1)


async def cache_filler_task(bot):
    while True:
        try:
            await fill_captcha_cache(bot)
        except Exception as e:
            print(f"Ошибка в cache_filler_task: {e}")
        await asyncio.sleep(5)