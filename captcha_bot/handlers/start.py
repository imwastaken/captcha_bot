from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, CommandObject
from requests import session

from db import get_user, create_user, get_ref_link_by_code, increment_ref_link_registrations
from keyboards import main_menu, sub_check_keyboard
from loader import bot
from db import get_all_channels

router = Router()

@router.message(CommandStart(deep_link=True))
async def start_deep_link(message: Message, command: CommandObject):
    user = await get_user(message.from_user.id)
    arg = command.args
    
    if not user:
        refr_id = None
        ref_link_id = None
        
        if arg:
            if arg.isdigit():
                refr_id = int(arg)
            else:
                link = await get_ref_link_by_code(arg)
                if link:
                    ref_link_id = link.id
                    await increment_ref_link_registrations(link.id)
        
        await create_user(
            user_id=message.from_user.id,
            username=message.from_user.username,
            refr_id=refr_id,
            ref_link_id=ref_link_id
        )

    await message.answer(
        "🎰 <b>Добро пожаловать!</b>\n\n"
        "Решайте капчи и зарабатывайте деньги!\n"
        "За каждую решённую капчу вы получаете оплату.",
        reply_markup=main_menu()
    )

@router.message(CommandStart())
async def start(message: Message):
    user = await get_user(message.from_user.id)
    if not user:
        await create_user(
            user_id=message.from_user.id,
            username=message.from_user.username
        )
    
    await message.answer(
        "🎰 <b>Добро пожаловать!</b>\n\n"
        "Решайте капчи и зарабатывайте деньги!\n"
        "За каждую решённую капчу вы получаете оплату.",
        reply_markup=main_menu()
    )

@router.callback_query(F.data == "main_menu")
async def main_menu_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.delete()
    await callback.message.answer(
        "🎰 <b>Главное меню</b>\n\n"
        "Выберите действие:",
        reply_markup=main_menu()
    )

@router.callback_query(F.data == "check_sub")
async def check_sub_handler(callback: CallbackQuery):
    channels = await get_all_channels()
    user_id = callback.from_user.id
    not_subscribed = []
    
    for channel in channels:
        try:
            member = await bot.get_chat_member(channel.channel_id, user_id)
            if member.status in ["left", "kicked"]:
                not_subscribed.append(channel)
        except:
            pass
    
    if not_subscribed:
        await callback.answer("❌ Вы не подписаны на все каналы!", show_alert=True)
        return
    
    await callback.message.edit_text(
        "🎰 <b>Главное меню</b>\n\n"
        "Выберите действие:",
        reply_markup=main_menu()
    )
