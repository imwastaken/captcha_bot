from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable
from loader import bot
from db import get_all_channels, get_user, create_user
from keyboards import sub_check_keyboard


class SubMiddleware(BaseMiddleware):
    async def __call__(
            self,
            handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
            event: Message | CallbackQuery,
            data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id

        user = await get_user(user_id)
        if not user:
            username = event.from_user.username
            await create_user(user_id=user_id, username=username)

        if isinstance(event, CallbackQuery) and event.data == "check_sub":
            return await handler(event, data)

        channels = await get_all_channels()
        if not channels:
            return await handler(event, data)

        not_subscribed = []

        for channel in channels:
            try:
                member = await bot.get_chat_member(channel.channel_id, user_id)
                if member.status in ["left", "kicked"]:
                    not_subscribed.append(channel)
            except:
                pass

        if not_subscribed:
            text = "❌ <b>Для использования бота подпишитесь на каналы:</b>"
            if isinstance(event, Message):
                await event.answer(text, reply_markup=sub_check_keyboard(not_subscribed))
            else:
                await event.message.edit_text(text, reply_markup=sub_check_keyboard(not_subscribed))
            return

        return await handler(event, data)