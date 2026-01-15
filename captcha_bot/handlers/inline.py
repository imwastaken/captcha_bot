from aiogram import Router
from aiogram.types import InlineQuery, InlineQueryResultArticle, InputTextMessageContent, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from loader import bot

router = Router()


@router.inline_query()
async def inline_handler(query: InlineQuery):
    bot_info = await bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={query.from_user.id}"

    text = (
        "💰 <b>Зарабатывай на решении капч!</b>\n\n"
        "✅ Моментальные выплаты\n"
        "✅ Вывод от 1000₽\n\n"
        "👇 Жми на кнопку и начинай зарабатывать!"
    )

    builder = InlineKeyboardBuilder()
    builder.button(text="🚀 Начать зарабатывать", url=ref_link)

    result = InlineQueryResultArticle(
        id="ref_link",
        title="📨 Отправить приглашение",
        description="Пригласи друга и получи бонус!",
        thumbnail_url="https://img.icons8.com/color/96/money-bag.png",
        input_message_content=InputTextMessageContent(
            message_text=text,
            parse_mode="HTML"
        ),
        reply_markup=builder.as_markup()
    )

    await query.answer([result], cache_time=1, is_personal=True)