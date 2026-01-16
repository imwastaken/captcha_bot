from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from db import get_settings
from keyboards import build_ad_keyboard, main_menu

router = Router()


@router.callback_query(F.data == "ad_1000")
async def ad_1000_handler(callback: CallbackQuery):
    settings = await get_settings()

    if not settings.ad_1000_text:
        await callback.answer("Реклама не настроена", show_alert=True)
        return

    kb = build_ad_keyboard(settings.ad_1000_buttons) if settings.ad_1000_buttons else None

    if settings.ad_1000_photo:
        await callback.message.delete()
        await callback.message.answer_photo(
            photo=settings.ad_1000_photo,
            caption=settings.ad_1000_text,
            reply_markup=kb
        )
    else:
        await callback.message.edit_text(settings.ad_1000_text, reply_markup=kb)

    await callback.message.answer("🏠 Главное меню", reply_markup=main_menu())


@router.message(F.text == "💵 1.000₽")
async def ad_1000_text_handler(message: Message):
    settings = await get_settings()

    if not settings.ad_1000_text:
        await message.answer("Реклама не настроена")
        return

    kb = build_ad_keyboard(settings.ad_1000_buttons) if settings.ad_1000_buttons else None

    if settings.ad_1000_photo:
        await message.answer_photo(
            photo=settings.ad_1000_photo,
            caption=settings.ad_1000_text,
            reply_markup=kb
        )
    else:
        await message.answer(settings.ad_1000_text, reply_markup=kb)