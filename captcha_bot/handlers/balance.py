from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from db import get_user, get_referrals_count, get_settings, create_withdrawal
from keyboards import balance_keyboard, cancel_keyboard, main_menu, build_ad_keyboard
from loader import bot

router = Router()


class WithdrawState(StatesGroup):
    card_number = State()


@router.callback_query(F.data == "balance")
async def balance_handler(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)

    text = f"💰 <b>Баланс</b>\n\nВаш баланс: {user.balance}₽"

    await callback.message.edit_text(text, reply_markup=balance_keyboard())


@router.message(F.text == "💰 Баланс")
async def balance_text_handler(message: Message):
    user = await get_user(message.from_user.id)

    text = f"💰 <b>Баланс</b>\n\nВаш баланс: {user.balance}₽"

    await message.answer(text, reply_markup=balance_keyboard())


@router.callback_query(F.data == "withdraw")
async def withdraw_handler(callback: CallbackQuery, state: FSMContext):
    user = await get_user(callback.from_user.id)
    settings = await get_settings()
    referrals = await get_referrals_count(callback.from_user.id)
    bot_info = await bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={callback.from_user.id}"

    if user.balance < settings.min_withdrawal:
        text = (
            f"❌ <b>Недостаточно средств</b>\n\n"
            f"Минимальная сумма для вывода: {settings.min_withdrawal}₽\n"
            f"Ваш баланс: {user.balance}₽"
        )
        await callback.message.edit_text(text, reply_markup=balance_keyboard())
        return

    if referrals < settings.min_referrals:
        text = (
            f"❌ <b>Недостаточно рефералов</b>\n\n"
            f"Для вывода необходимо пригласить {settings.min_referrals} рефералов.\n"
            f"Ваших рефералов: {referrals}\n\n"
            f"🔗 Ваша реферальная ссылка:\n<code>{ref_link}</code>"
        )
        await callback.message.edit_text(text, reply_markup=balance_keyboard())
        return

    await state.set_state(WithdrawState.card_number)
    await state.update_data(amount=user.balance)

    await callback.message.edit_text(
        f"💳 <b>Вывод средств</b>\n\n"
        f"Сумма к выводу: {user.balance}₽\n\n"
        f"Введите номер карты:",
        reply_markup=cancel_keyboard()
    )


@router.message(WithdrawState.card_number)
async def process_card_number(message: Message, state: FSMContext):
    card = message.text.replace(" ", "")

    if not card.isdigit() or len(card) < 13:
        await message.answer("❌ Неверный номер карты. Попробуйте ещё раз:")
        return

    data = await state.get_data()
    amount = data.get("amount")

    await create_withdrawal(message.from_user.id, amount, card)
    await state.clear()

    await message.answer(
        f"✅ <b>Заявка на вывод создана!</b>\n\n"
        f"Сумма: {amount}₽\n"
        f"Карта: {card[:4]}****{card[-4:]}\n\n"
        f"⏳ Вывод будет выполнен в течение 7 дней.",
        reply_markup=main_menu()
    )

    settings = await get_settings()
    if settings.ad_withdrawal_text:
        kb = build_ad_keyboard(settings.ad_withdrawal_buttons) if settings.ad_withdrawal_buttons else None
        if settings.ad_withdrawal_photo:
            await message.answer_photo(photo=settings.ad_withdrawal_photo, caption=settings.ad_withdrawal_text,
                                       reply_markup=kb)
        else:
            await message.answer(settings.ad_withdrawal_text, reply_markup=kb)