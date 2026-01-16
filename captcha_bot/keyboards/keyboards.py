from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup
import json

def main_menu() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="🔢 Решать капчи")
    builder.button(text="👤 Профиль")
    builder.button(text="💰 Баланс")
    builder.button(text="💵 1.000₽")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def captcha_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⏭ Пропустить", callback_data="skip_captcha")
    builder.button(text="🏠 Главное меню", callback_data="main_menu")
    builder.adjust(1)
    return builder.as_markup()

def profile_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="👥 Рефералы", callback_data="referrals")
    builder.button(text="📋 Мои выводы", callback_data="my_withdrawals")
    builder.button(text="🏠 Главное меню", callback_data="main_menu")
    builder.adjust(2)
    return builder.as_markup()

def referrals_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="💌 Отправить", switch_inline_query="")
    builder.button(text="🤝 Бесплатные рефералы", url="https://t.me/")
    builder.button(text="🔙 Назад", callback_data="profile")
    builder.adjust(1)
    return builder.as_markup()

def balance_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="💸 Вывести", callback_data="withdraw")
    builder.button(text="🏠 Главное меню", callback_data="main_menu")
    builder.adjust(1)
    return builder.as_markup()

def back_keyboard(callback: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Назад", callback_data=callback)
    return builder.as_markup()

def cancel_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Отмена", callback_data="main_menu")
    return builder.as_markup()

def sub_check_keyboard(channels: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for ch in channels:
        builder.button(text=f"📢 {ch.channel_name}", url=ch.channel_url)
    builder.button(text="✅ Проверить подписку", callback_data="check_sub")
    builder.adjust(1)
    return builder.as_markup()

def admin_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Статистика", callback_data="admin_stats")
    builder.button(text="🔗 Реф. ссылки", callback_data="admin_links")
    builder.button(text="📢 Рассылка", callback_data="admin_broadcast")
    builder.button(text="📺 Каналы ОП", callback_data="admin_channels")
    builder.button(text="⚙️ Настройки", callback_data="admin_settings")
    builder.button(text="🖼 Реклама 1000₽", callback_data="admin_ad_1000")
    builder.button(text="🖼 Реклама вывода", callback_data="admin_ad_withdrawal")
    builder.adjust(2)
    return builder.as_markup()

def admin_back() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Назад", callback_data="admin_panel")
    return builder.as_markup()

def build_ad_keyboard(buttons_json: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if buttons_json:
        try:
            buttons = json.loads(buttons_json)
            for btn in buttons:
                builder.button(text=btn["text"], url=btn["url"])
            builder.adjust(1)
        except:
            pass
    return builder.as_markup()