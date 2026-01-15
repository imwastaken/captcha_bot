from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import settings
from db import (
    get_total_users, get_all_ref_links, create_ref_link, get_settings,
    update_settings, get_all_channels, add_channel, remove_channel,
    get_all_users, get_user, set_user_balance
)
from keyboards import admin_menu, admin_back
from loader import bot
import json
import asyncio

router = Router()


class AdminState(StatesGroup):
    create_link_name = State()
    create_link_code = State()
    broadcast_content = State()
    add_channel_id = State()
    add_channel_name = State()
    add_channel_url = State()
    set_captcha_reward = State()
    set_min_withdrawal = State()
    set_min_referrals = State()
    set_user_balance_id = State()
    set_user_balance_amount = State()
    ad_1000_text = State()
    ad_1000_photo = State()
    ad_1000_buttons = State()
    ad_withdrawal_text = State()
    ad_withdrawal_photo = State()
    ad_withdrawal_buttons = State()


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids


@router.message(Command("admin"))
async def admin_command(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer("🛠 <b>Админ-панель</b>", reply_markup=admin_menu())


@router.callback_query(F.data == "admin_panel")
async def admin_panel(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text("🛠 <b>Админ-панель</b>", reply_markup=admin_menu())


@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return

    total_users = await get_total_users()
    links = await get_all_ref_links()

    text = f"📊 <b>Статистика</b>\n\n👥 Всего пользователей: {total_users}\n\n"

    if links:
        text += "📎 <b>Реф. ссылки:</b>\n"
        for link in links:
            text += f"• {link.name}: {link.clicks} кликов, {link.registrations} рег.\n"

    await callback.message.edit_text(text, reply_markup=admin_back())


@router.callback_query(F.data == "admin_links")
async def admin_links(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return

    links = await get_all_ref_links()
    bot_info = await bot.get_me()

    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Создать ссылку", callback_data="create_ref_link")
    builder.button(text="🔙 Назад", callback_data="admin_panel")
    builder.adjust(1)

    text = "🔗 <b>Реф. ссылки</b>\n\n"
    if links:
        for link in links:
            url = f"https://t.me/{bot_info.username}?start={link.code}"
            text += f"• <b>{link.name}</b>\n  📎 <code>{url}</code>\n  👆 {link.clicks} кликов | ✅ {link.registrations} рег.\n\n"
    else:
        text += "Ссылок пока нет."

    await callback.message.edit_text(text, reply_markup=builder.as_markup())


@router.callback_query(F.data == "create_ref_link")
async def create_ref_link_handler(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.create_link_name)
    await callback.message.edit_text("Введите название ссылки:", reply_markup=admin_back())


@router.message(AdminState.create_link_name)
async def process_link_name(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(link_name=message.text)
    await state.set_state(AdminState.create_link_code)
    await message.answer("Введите код ссылки (латиница, без пробелов):")


@router.message(AdminState.create_link_code)
async def process_link_code(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    data = await state.get_data()
    await create_ref_link(data["link_name"], message.text)
    await state.clear()

    bot_info = await bot.get_me()
    url = f"https://t.me/{bot_info.username}?start={message.text}"
    await message.answer(f"✅ Ссылка создана!\n\n{url}", reply_markup=admin_menu())


@router.callback_query(F.data == "admin_broadcast")
async def admin_broadcast(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.broadcast_content)
    await callback.message.edit_text(
        "📢 <b>Рассылка</b>\n\n"
        "Отправьте сообщение для рассылки (можно с фото, форматированием).\n\n"
        "Для добавления кнопок после текста добавьте:\n"
        "<code>[Текст кнопки](URL)</code>",
        reply_markup=admin_back()
    )


@router.message(AdminState.broadcast_content)
async def process_broadcast(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()

    users = await get_all_users()
    success = 0
    failed = 0

    text = message.text or message.caption or ""
    buttons = []

    import re
    pattern = r'\[(.+?)\]\((.+?)\)'
    matches = re.findall(pattern, text)
    for match in matches:
        buttons.append({"text": match[0], "url": match[1]})
    text = re.sub(pattern, '', text).strip()

    builder = InlineKeyboardBuilder()
    for btn in buttons:
        builder.button(text=btn["text"], url=btn["url"])
    builder.adjust(1)
    kb = builder.as_markup() if buttons else None

    for user in users:
        try:
            if message.photo:
                await bot.send_photo(user.id, message.photo[-1].file_id, caption=text, reply_markup=kb)
            else:
                await bot.send_message(user.id, text, reply_markup=kb)
            success += 1
        except:
            failed += 1
        await asyncio.sleep(0.05)

    await message.answer(f"✅ Рассылка завершена!\n\n✅ Успешно: {success}\n❌ Ошибок: {failed}",
                         reply_markup=admin_menu())


@router.callback_query(F.data == "admin_channels")
async def admin_channels(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return

    channels = await get_all_channels()

    builder = InlineKeyboardBuilder()
    for ch in channels:
        builder.button(text=f"❌ {ch.channel_name}", callback_data=f"del_channel_{ch.channel_id}")
    builder.button(text="➕ Добавить канал", callback_data="add_channel")
    builder.button(text="🔙 Назад", callback_data="admin_panel")
    builder.adjust(1)

    text = "📺 <b>Каналы ОП</b>\n\n"
    if channels:
        for ch in channels:
            text += f"• {ch.channel_name} ({ch.channel_id})\n"
    else:
        text += "Каналов пока нет."

    await callback.message.edit_text(text, reply_markup=builder.as_markup())


@router.callback_query(F.data.startswith("del_channel_"))
async def del_channel(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    channel_id = int(callback.data.split("_")[2])
    await remove_channel(channel_id)
    await callback.answer("✅ Канал удалён")
    await admin_channels(callback)


@router.callback_query(F.data == "add_channel")
async def add_channel_handler(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.add_channel_id)
    await callback.message.edit_text("Введите ID канала:", reply_markup=admin_back())


@router.message(AdminState.add_channel_id)
async def process_channel_id(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        channel_id = int(message.text)
        await state.update_data(channel_id=channel_id)
        await state.set_state(AdminState.add_channel_name)
        await message.answer("Введите название канала:")
    except:
        await message.answer("❌ Неверный ID. Введите число:")


@router.message(AdminState.add_channel_name)
async def process_channel_name(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(channel_name=message.text)
    await state.set_state(AdminState.add_channel_url)
    await message.answer("Введите URL канала (например https://t.me/channel):")


@router.message(AdminState.add_channel_url)
async def process_channel_url(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    data = await state.get_data()
    await add_channel(data["channel_id"], data["channel_name"], message.text)
    await state.clear()
    await message.answer("✅ Канал добавлен!", reply_markup=admin_menu())


@router.callback_query(F.data == "admin_settings")
async def admin_settings_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return

    s = await get_settings()

    builder = InlineKeyboardBuilder()
    builder.button(text="💰 Награда за капчу", callback_data="set_captcha_reward")
    builder.button(text="💵 Мин. вывод", callback_data="set_min_withdrawal")
    builder.button(text="👥 Мин. рефералов", callback_data="set_min_referrals")
    builder.button(text="👤 Изменить баланс юзера", callback_data="set_user_balance")
    builder.button(text="🔙 Назад", callback_data="admin_panel")
    builder.adjust(1)

    text = (
        f"⚙️ <b>Настройки</b>\n\n"
        f"💰 Награда за капчу: {s.captcha_reward}₽\n"
        f"💵 Мин. сумма вывода: {s.min_withdrawal}₽\n"
        f"👥 Мин. рефералов для вывода: {s.min_referrals}"
    )

    await callback.message.edit_text(text, reply_markup=builder.as_markup())


@router.callback_query(F.data == "set_captcha_reward")
async def set_captcha_reward(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.set_captcha_reward)
    await callback.message.edit_text("Введите новую награду за капчу (в рублях):", reply_markup=admin_back())


@router.message(AdminState.set_captcha_reward)
async def process_captcha_reward(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        reward = int(message.text)
        await update_settings(captcha_reward=reward)
        await state.clear()
        await message.answer(f"✅ Награда установлена: {reward}₽", reply_markup=admin_menu())
    except:
        await message.answer("❌ Введите число:")


@router.callback_query(F.data == "set_min_withdrawal")
async def set_min_withdrawal(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.set_min_withdrawal)
    await callback.message.edit_text("Введите минимальную сумму вывода:", reply_markup=admin_back())


@router.message(AdminState.set_min_withdrawal)
async def process_min_withdrawal(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        amount = int(message.text)
        await update_settings(min_withdrawal=amount)
        await state.clear()
        await message.answer(f"✅ Мин. сумма вывода: {amount}₽", reply_markup=admin_menu())
    except:
        await message.answer("❌ Введите число:")


@router.callback_query(F.data == "set_min_referrals")
async def set_min_referrals(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.set_min_referrals)
    await callback.message.edit_text("Введите минимальное кол-во рефералов для вывода:", reply_markup=admin_back())


@router.message(AdminState.set_min_referrals)
async def process_min_referrals(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        count = int(message.text)
        await update_settings(min_referrals=count)
        await state.clear()
        await message.answer(f"✅ Мин. рефералов: {count}", reply_markup=admin_menu())
    except:
        await message.answer("❌ Введите число:")


@router.callback_query(F.data == "set_user_balance")
async def set_user_balance_handler(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.set_user_balance_id)
    await callback.message.edit_text("Введите ID пользователя:", reply_markup=admin_back())


@router.message(AdminState.set_user_balance_id)
async def process_user_balance_id(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        user_id = int(message.text)
        user = await get_user(user_id)
        if not user:
            await message.answer("❌ Пользователь не найден. Введите ID:")
            return
        await state.update_data(user_id=user_id)
        await state.set_state(AdminState.set_user_balance_amount)
        await message.answer(f"Текущий баланс: {user.balance}₽\nВведите новый баланс:")
    except:
        await message.answer("❌ Введите число:")


@router.message(AdminState.set_user_balance_amount)
async def process_user_balance_amount(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        data = await state.get_data()
        balance = int(message.text)
        await set_user_balance(data["user_id"], balance)
        await state.clear()
        await message.answer(f"✅ Баланс пользователя {data['user_id']} изменён на {balance}₽",
                             reply_markup=admin_menu())
    except:
        await message.answer("❌ Введите число:")


@router.callback_query(F.data == "admin_ad_1000")
async def admin_ad_1000(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.ad_1000_text)
    await callback.message.edit_text(
        "🖼 <b>Реклама 1000₽</b>\n\n"
        "Отправьте текст рекламы (можно с форматированием).\n"
        "Отправьте '-' чтобы пропустить.",
        reply_markup=admin_back()
    )


@router.message(AdminState.ad_1000_text)
async def process_ad_1000_text(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    text = message.text if message.text != "-" else None
    await state.update_data(ad_text=text)
    await state.set_state(AdminState.ad_1000_photo)
    await message.answer("Отправьте фото или '-' чтобы пропустить:")


@router.message(AdminState.ad_1000_photo)
async def process_ad_1000_photo(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    photo = message.photo[-1].file_id if message.photo else None
    await state.update_data(ad_photo=photo)
    await state.set_state(AdminState.ad_1000_buttons)
    await message.answer(
        "Отправьте кнопки в формате:\n"
        "<code>Текст|ссылка\nТекст2|ссылка2</code>\n\n"
        "Или '-' чтобы пропустить:"
    )


@router.message(AdminState.ad_1000_buttons)
async def process_ad_1000_buttons(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    data = await state.get_data()
    buttons = None

    if message.text != "-":
        try:
            buttons_list = []
            for line in message.text.strip().split("\n"):
                if "|" in line:
                    text, url = line.split("|", 1)
                    buttons_list.append({"text": text.strip(), "url": url.strip()})
            buttons = json.dumps(buttons_list)
        except:
            await message.answer("❌ Неверный формат. Используйте:\nТекст|ссылка\nТекст2|ссылка2")
            return

    await update_settings(
        ad_1000_text=data.get("ad_text"),
        ad_1000_photo=data.get("ad_photo"),
        ad_1000_buttons=buttons
    )
    await state.clear()
    await message.answer("✅ Реклама 1000₽ обновлена!", reply_markup=admin_menu())


@router.callback_query(F.data == "admin_ad_withdrawal")
async def admin_ad_withdrawal(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.ad_withdrawal_text)
    await callback.message.edit_text(
        "🖼 <b>Реклама после вывода</b>\n\n"
        "Отправьте текст рекламы (можно с форматированием).\n"
        "Отправьте '-' чтобы пропустить.",
        reply_markup=admin_back()
    )


@router.message(AdminState.ad_withdrawal_text)
async def process_ad_withdrawal_text(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    text = message.text if message.text != "-" else None
    await state.update_data(ad_text=text)
    await state.set_state(AdminState.ad_withdrawal_photo)
    await message.answer("Отправьте фото или '-' чтобы пропустить:")


@router.message(AdminState.ad_withdrawal_photo)
async def process_ad_withdrawal_photo(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    photo = message.photo[-1].file_id if message.photo else None
    await state.update_data(ad_photo=photo)
    await state.set_state(AdminState.ad_withdrawal_buttons)
    await message.answer(
        "Отправьте кнопки в формате:\n"
        "<code>Текст|ссылка\nТекст2|ссылка2</code>\n\n"
        "Или '-' чтобы пропустить:"
    )


@router.message(AdminState.ad_withdrawal_buttons)
async def process_ad_withdrawal_buttons(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    data = await state.get_data()
    buttons = None

    if message.text != "-":
        try:
            buttons_list = []
            for line in message.text.strip().split("\n"):
                if "|" in line:
                    text, url = line.split("|", 1)
                    buttons_list.append({"text": text.strip(), "url": url.strip()})
            buttons = json.dumps(buttons_list)
        except:
            await message.answer("❌ Неверный формат. Используйте:\nТекст|ссылка\nТекст2|ссылка2")
            return

    await update_settings(
        ad_withdrawal_text=data.get("ad_text"),
        ad_withdrawal_photo=data.get("ad_photo"),
        ad_withdrawal_buttons=buttons
    )
    await state.clear()
    await message.answer("✅ Реклама после вывода обновлена!", reply_markup=admin_menu())