from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from database.models import create_user
from handlers.states import RegistrationStates
from keyboards.reply_kb import get_main_menu_keyboard, get_contact_keyboard, get_remove_keyboard
from utils.filters import IsValidName
from utils.i18n import t

router = Router(name="registration")


@router.message(Command("cancel"))
@router.message(RegistrationStates.waiting_first_name, F.text.in_({"❌ Отмена", "❌ Cancel"}))
@router.message(RegistrationStates.waiting_last_name, F.text.in_({"❌ Отмена", "❌ Cancel"}))
@router.message(RegistrationStates.waiting_contact, F.text.in_({"❌ Отмена", "❌ Cancel"}))
async def cancel_registration(message: Message, state: FSMContext):
    """Ro'yxatdan o'tishni bekor qilish."""
    data = await state.get_data()
    lang = data.get("language", "ru")
    await state.clear()
    await message.answer(t("cancelled", lang))


@router.message(RegistrationStates.waiting_first_name, IsValidName())
async def process_first_name_valid(message: Message, state: FSMContext):
    """To'g'ri ism kiritildi."""
    first_name = message.text.strip()
    data = await state.get_data()
    lang = data.get("language", "ru")

    await state.update_data(first_name=first_name)
    await state.set_state(RegistrationStates.waiting_last_name)
    await message.answer(t("enter_last_name", lang))


@router.message(RegistrationStates.waiting_first_name)
async def process_first_name_invalid(message: Message, state: FSMContext):
    """Noto'g'ri ism kiritildi (faqat harflar, 2-50 belgi)."""
    data = await state.get_data()
    lang = data.get("language", "ru")
    await message.answer(t("invalid_name", lang))


@router.message(RegistrationStates.waiting_last_name, IsValidName())
async def process_last_name_valid(message: Message, state: FSMContext):
    """To'g'ri familiya kiritildi."""
    last_name = message.text.strip()
    data = await state.get_data()
    lang = data.get("language", "ru")

    await state.update_data(last_name=last_name)
    await state.set_state(RegistrationStates.waiting_contact)
    await message.answer(
        t("share_contact", lang),
        reply_markup=get_contact_keyboard(lang)
    )


@router.message(RegistrationStates.waiting_last_name)
async def process_last_name_invalid(message: Message, state: FSMContext):
    """Noto'g'ri familiya kiritildi."""
    data = await state.get_data()
    lang = data.get("language", "ru")
    await message.answer(t("invalid_last_name", lang))


@router.message(RegistrationStates.waiting_contact, F.contact)
async def process_contact_valid(message: Message, state: FSMContext):
    """Telefon raqam Share Contact tugmasi orqali yuborildi."""
    contact = message.contact
    data = await state.get_data()
    lang = data.get("language", "ru")

    # Xavfsizlik: Boshqa odamning kontaktini yuborsa rad etiladi
    contact_user_id = getattr(contact, "user_id", None)
    from_user_id = getattr(message.from_user, "id", None)
    if contact_user_id and from_user_id and contact_user_id != from_user_id:
        await message.answer(
            t("contact_only", lang),
            reply_markup=get_contact_keyboard(lang)
        )
        return

    phone = getattr(contact, "phone_number", "")
    if not phone.startswith("+"):
        phone = f"+{phone}"

    first_name = data.get("first_name", getattr(message.from_user, "first_name", "") or "")
    last_name = data.get("last_name", getattr(message.from_user, "last_name", "") or "")
    telegram_id = from_user_id

    # Bazaga foydalanuvchini yozish
    await create_user(
        telegram_id=telegram_id,
        first_name=first_name,
        last_name=last_name,
        phone=phone,
        language=lang
    )

    await state.clear()
    await message.answer(
        t("registration_complete", lang, name=first_name),
        reply_markup=get_main_menu_keyboard(lang)
    )


@router.message(RegistrationStates.waiting_contact)
async def process_contact_invalid(message: Message, state: FSMContext):
    """Kontakt tugmasidan boshqa narsa yuborilganda rad etiladi."""
    data = await state.get_data()
    lang = data.get("language", "ru")
    await message.answer(
        t("contact_only", lang),
        reply_markup=get_contact_keyboard(lang)
    )


# Testlar va tashqi chaqiruvlar uchun nomlar
from handlers.start import process_language_selection as process_language_choice

process_first_name = process_first_name_valid
process_last_name = process_last_name_valid
process_contact = process_contact_valid
process_cancel = cancel_registration


