from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.models import get_user, update_user_field
from handlers.states import ProfileEditStates, LocationStates
from keyboards.reply_kb import get_cancel_keyboard, get_main_menu_keyboard
from keyboards.inline_kb import get_profile_keyboard
from utils.filters import IsValidName
from utils.i18n import t

router = Router(name="profile")


async def render_profile_message(user_id: int, message: Message | CallbackQuery, is_edit: bool = False):
    """Foydalanuvchi profilini chiqaruvchi yordamchi funksiya."""
    user = await get_user(user_id)
    if not user:
        return

    lang = user.get("language", "ru")
    first_name = user.get("first_name", "")
    last_name = user.get("last_name", "")
    phone = user.get("phone", "")
    address = user.get("address_text") or t("not_set", lang)
    language_display = "🇷🇺 Русский" if lang == "ru" else "🇬🇧 English"
    created_at = str(user.get("created_at", ""))[:10]

    profile_text = t(
        "profile_title",
        lang,
        first_name=first_name,
        last_name=last_name,
        phone=phone,
        address=address,
        language=language_display,
        created_at=created_at
    )
    keyboard = get_profile_keyboard(lang)

    if isinstance(message, CallbackQuery):
        try:
            await message.message.edit_text(profile_text, reply_markup=keyboard, parse_mode="HTML")
        except Exception:
            await message.message.answer(profile_text, reply_markup=keyboard, parse_mode="HTML")
    else:
        await message.answer(profile_text, reply_markup=keyboard, parse_mode="HTML")


@router.message(F.text.in_({"👤 Профиль", "👤 Profile"}))
async def handle_profile_menu(message: Message, state: FSMContext):
    """Asosiy menyudan profil tugmasi bosilganda."""
    await state.clear()
    await render_profile_message(message.from_user.id, message)


@router.callback_query(F.data == "edit_first_name")
async def cb_start_edit_first_name(callback: CallbackQuery, state: FSMContext):
    """Ismni o'zgartirishni boshlash."""
    user = await get_user(callback.from_user.id)
    lang = user.get("language", "ru") if user else "ru"

    await state.set_state(ProfileEditStates.editing_first_name)
    await callback.message.answer(
        t("enter_new_first_name", lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    await callback.answer()


@router.message(ProfileEditStates.editing_first_name, IsValidName())
async def process_edit_first_name(message: Message, state: FSMContext):
    """Yangi ism saqlandi."""
    new_first_name = message.text.strip()
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"

    await update_user_field(message.from_user.id, "first_name", new_first_name)
    await state.clear()

    await message.answer(
        t("updated_successfully", lang),
        reply_markup=get_main_menu_keyboard(lang)
    )
    await render_profile_message(message.from_user.id, message)


@router.message(ProfileEditStates.editing_first_name)
async def process_invalid_edit_first_name(message: Message, state: FSMContext):
    """Noto'g'ri yangi ism."""
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    await message.answer(t("invalid_name", lang))


@router.callback_query(F.data == "edit_last_name")
async def cb_start_edit_last_name(callback: CallbackQuery, state: FSMContext):
    """Familiyani o'zgartirishni boshlash."""
    user = await get_user(callback.from_user.id)
    lang = user.get("language", "ru") if user else "ru"

    await state.set_state(ProfileEditStates.editing_last_name)
    await callback.message.answer(
        t("enter_new_last_name", lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    await callback.answer()


@router.message(ProfileEditStates.editing_last_name, IsValidName())
async def process_edit_last_name(message: Message, state: FSMContext):
    """Yangi familiya saqlandi."""
    new_last_name = message.text.strip()
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"

    await update_user_field(message.from_user.id, "last_name", new_last_name)
    await state.clear()

    await message.answer(
        t("updated_successfully", lang),
        reply_markup=get_main_menu_keyboard(lang)
    )
    await render_profile_message(message.from_user.id, message)


@router.message(ProfileEditStates.editing_last_name)
async def process_invalid_edit_last_name(message: Message, state: FSMContext):
    """Noto'g'ri yangi familiya."""
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    await message.answer(t("invalid_last_name", lang))


@router.callback_query(F.data == "edit_address")
async def cb_start_edit_address_from_profile(callback: CallbackQuery, state: FSMContext):
    """Profildan manzilni o'zgartirishni boshlash."""
    user = await get_user(callback.from_user.id)
    lang = user.get("language", "ru") if user else "ru"

    await state.set_state(LocationStates.waiting_address_text)
    await callback.message.answer(
        t("enter_address_text", lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    await callback.answer()
