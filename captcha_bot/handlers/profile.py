from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from db import get_user, get_referrals_count, get_user_withdrawals
from keyboards import profile_keyboard, back_keyboard
from loader import bot

router = Router()


@router.callback_query(F.data == "profile")
async def profile_handler(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    referrals = await get_referrals_count(callback.from_user.id)

    text = (
        f"👤 <b>Профиль</b>\n\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"👤 Юзернейм: @{callback.from_user.username or 'не указан'}\n"
        f"📊 Рефералов: {referrals}\n"
        f"💰 Баланс: {user.balance}₽\n"
        f"💵 Заработано всего: {user.total_earned}₽\n"
        f"🔢 Капч решено: {user.captchas_solved}"
    )

    await callback.message.edit_text(text, reply_markup=profile_keyboard())


@router.message(F.text == "👤 Профиль")
async def profile_text_handler(message: Message):
    user = await get_user(message.from_user.id)
    referrals = await get_referrals_count(message.from_user.id)

    text = (
        f"👤 <b>Профиль</b>\n\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"👤 Юзернейм: @{message.from_user.username or 'не указан'}\n"
        f"📊 Рефералов: {referrals}\n"
        f"💰 Баланс: {user.balance}₽\n"
        f"💵 Заработано всего: {user.total_earned}₽\n"
        f"🔢 Капч решено: {user.captchas_solved}"
    )

    await message.answer(text, reply_markup=profile_keyboard())


@router.callback_query(F.data == "referrals")
async def referrals_handler(callback: CallbackQuery):
    referrals = await get_referrals_count(callback.from_user.id)
    bot_info = await bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={callback.from_user.id}"

    builder = InlineKeyboardBuilder()
    builder.button(text="💌 Отправить", switch_inline_query="")
    builder.button(text="🔙 Назад", callback_data="profile")
    builder.adjust(1)

    text = (
        f"👥 <b>Рефералы</b>\n\n"
        f"👥 Рефералов: {referrals}\n\n"
        f"🔗 Ваша реферальная ссылка:\n<code>{ref_link}</code>\n\n"
        f"Нажмите «Отправить» чтобы пригласить друзей!"
    )

    await callback.message.edit_text(text, reply_markup=builder.as_markup())


@router.callback_query(F.data == "my_withdrawals")
async def my_withdrawals_handler(callback: CallbackQuery):
    withdrawals = await get_user_withdrawals(callback.from_user.id)

    if not withdrawals:
        text = "📋 <b>Мои выводы</b>\n\nУ вас пока нет выводов."
    else:
        text = "📋 <b>Мои выводы</b>\n\n"
        for w in withdrawals[:10]:
            status = "⏳ В обработке" if w.status == "pending" else "✅ Выполнен"
            text += f"• {w.amount}₽ - {status}\n"

    await callback.message.edit_text(text, reply_markup=back_keyboard("profile"))