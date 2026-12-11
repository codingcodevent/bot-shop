from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from database.models import get_user, update_user_field
from handlers.states import RegistrationStates
from keyboards.reply_kb import get_main_menu_keyboard
from keyboards.inline_kb import get_language_keyboard
from utils.i18n import t

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """
    /start komandasi:
    Agar foydalanuvchi DB'da bo'lsa — to'g'ridan-to'g'ri Asosiy Menyu.
    Agar bo'lmasa — til tanlash taklif etiladi.
    """
    await state.clear()
    telegram_id = message.from_user.id
    user = await get_user(telegram_id)

    if user:
        lang = user.get("language", "ru")
        name = user.get("first_name", message.from_user.first_name or "")
        text = t("welcome_back", lang, name=name)
        await message.answer(
            text,
            reply_markup=get_main_menu_keyboard(lang)
        )
    else:
        text = t("choose_language", "ru")
        await message.answer(
            text,
            reply_markup=get_language_keyboard()
        )


@router.callback_query(F.data.startswith("set_lang:") | F.data.startswith("lang:"))
async def process_language_selection(callback: CallbackQuery, state: FSMContext):
    """Til tanlanganda (ru yoki en)."""
    data = callback.data or ""
    lang = data.split(":")[-1]
    if lang not in ("ru", "en"):
        lang = "ru"

    telegram_id = callback.from_user.id
    user = await get_user(telegram_id)

    if user:
        # Allaqachon ro'yxatdan o'tgan bo'lsa — bazadagi tilni yangilaymiz
        await update_user_field(telegram_id, "language", lang)
        await callback.message.edit_text(t("language_set", lang))
        await callback.message.answer(
            t("main_menu_title", lang),
            reply_markup=get_main_menu_keyboard(lang)
        )
    else:
        # Yangi foydalanuvchi — ro'yxatdan o'tish bosqichiga o'tkazamiz
        await state.update_data(language=lang)
        await state.set_state(RegistrationStates.waiting_first_name)
        await callback.message.edit_text(t("language_set", lang))
        await callback.message.answer(t("enter_first_name", lang))

    await callback.answer()


@router.callback_query(F.data == "change_language")
async def cb_change_language(callback: CallbackQuery):
    """Profil menyusidan tilni o'zgartirish."""
    await callback.message.edit_text(
        t("choose_language", "ru"),
        reply_markup=get_language_keyboard()
    )
    await callback.answer()
