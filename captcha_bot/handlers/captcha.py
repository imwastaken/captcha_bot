from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, BufferedInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from utils import generate_captcha
from db import add_captcha_solved, get_settings, get_free_captcha, reset_captcha
from keyboards import captcha_keyboard, main_menu
from config import settings as app_settings

router = Router()


class CaptchaState(StatesGroup):
    solving = State()


@router.callback_query(F.data == "solve_captcha")
async def solve_captcha_handler(callback: CallbackQuery, state: FSMContext):
    await send_captcha(callback.message, state, edit=True)


@router.message(F.text == "🔢 Решать капчи")
async def solve_captcha_text_handler(message: Message, state: FSMContext):
    await send_captcha(message, state, edit=False)


@router.callback_query(F.data == "skip_captcha")
async def skip_captcha_handler(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    captcha_id = data.get("captcha_id")
    if captcha_id:
        await reset_captcha(captcha_id)

    await callback.answer("⏭ Капча пропущена")
    await send_captcha(callback.message, state, edit=False)


async def send_captcha(message: Message, state: FSMContext, edit: bool = False):
    settings = await get_settings()

    cached_captcha = None
    if app_settings.cache_channel_id:
        cached_captcha = await get_free_captcha()

    if cached_captcha:
        file_id = cached_captcha.file_id
        captcha_text = cached_captcha.answer
        captcha_id = cached_captcha.id

        await state.set_state(CaptchaState.solving)
        await state.update_data(captcha_answer=captcha_text, captcha_id=captcha_id)

        text = f"🔢 <b>Решите капчу</b>\n\nВведите символы с картинки.\nВознаграждение: {settings.captcha_reward}₽"

        if edit:
            await message.delete()

        await message.answer_photo(photo=file_id, caption=text, reply_markup=captcha_keyboard())
    else:
        captcha_bytes, captcha_text = generate_captcha()
        await state.set_state(CaptchaState.solving)
        await state.update_data(captcha_answer=captcha_text, captcha_id=None)

        photo = BufferedInputFile(captcha_bytes, filename="captcha.png")
        text = f"🔢 <b>Решите капчу</b>\n\nВведите символы с картинки.\nВознаграждение: {settings.captcha_reward}₽"

        if edit:
            await message.delete()

        await message.answer_photo(photo=photo, caption=text, reply_markup=captcha_keyboard())


@router.message(CaptchaState.solving)
async def check_captcha_handler(message: Message, state: FSMContext):
    data = await state.get_data()
    correct_answer = data.get("captcha_answer")
    settings = await get_settings()

    if message.text and message.text.upper() == correct_answer.upper():
        await add_captcha_solved(message.from_user.id, settings.captcha_reward)
        await message.answer(
            f"✅ <b>Верно!</b>\n\nВы заработали {settings.captcha_reward}₽",
        )
        await send_captcha(message, state, edit=False)
    else:
        captcha_id = data.get("captcha_id")
        if captcha_id:
            await reset_captcha(captcha_id)
        await message.answer("❌ Неверно! Попробуйте ещё раз или пропустите капчу.")