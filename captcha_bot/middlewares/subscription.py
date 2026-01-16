from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable
from loader import bot
from db import get_all_channels, get_user, create_user, get_ref_link_by_code, increment_ref_link_registrations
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
            refr_id = None
            ref_link_id = None

            if isinstance(event, Message) and event.text and event.text.startswith("/start "):
                arg = event.text.split(" ", 1)[1].strip()
                if arg:
                    if arg.isdigit():
                        refr_id = int(arg)
                    else:
                        link = await get_ref_link_by_code(arg)
                        if link:
                            ref_link_id = link.id
                            await increment_ref_link_registrations(link.id)

            await create_user(user_id=user_id, username=username, refr_id=refr_id, ref_link_id=ref_link_id)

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