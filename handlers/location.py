from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.models import get_user, update_user_location
from handlers.states import LocationStates
from keyboards.reply_kb import get_main_menu_keyboard, get_location_keyboard, get_cancel_keyboard
from keyboards.inline_kb import get_location_view_keyboard
from utils.i18n import t

router = Router(name="location")


@router.message(F.text.in_({"📍 Адрес", "📍 Address"}))
async def handle_location_menu(message: Message, state: FSMContext):
    """Asosiy menyudan 'Manzil' bosilganda."""
    await state.clear()
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    address_text = user.get("address_text") if user else None
    lat = user.get("latitude") if user else None
    lon = user.get("longitude") if user else None

    if address_text:
        if lat is not None and lon is not None:
            await message.answer_location(latitude=lat, longitude=lon)
        await message.answer(
            t("current_address", lang, address=address_text),
            reply_markup=get_location_view_keyboard(lang, latitude=lat, longitude=lon),
            parse_mode="HTML"
        )
    else:
        await state.set_state(LocationStates.waiting_address_text)
        await message.answer(
            f"{t('no_address', lang)}\n\n{t('enter_address_text', lang)}",
            reply_markup=get_cancel_keyboard(lang)
        )


@router.callback_query(F.data.in_({"start_change_address", "change_address", "profile:edit_address"}))
async def cb_start_change_address(callback: CallbackQuery, state: FSMContext):
    """Manzilni o'zgartirishni boshlash (inline tugma orqali)."""
    user = await get_user(callback.from_user.id)
    lang = user.get("language", "ru") if user else "ru"

    await state.set_state(LocationStates.waiting_address_text)
    await callback.message.answer(
        t("enter_address_text", lang),
        reply_markup=get_cancel_keyboard(lang)
    )
    await callback.answer()


@router.message(LocationStates.waiting_address_text, F.text.in_({"❌ Отмена", "❌ Cancel"}))
@router.message(LocationStates.waiting_location, F.text.in_({"❌ Отмена", "❌ Cancel"}))
async def cancel_location_flow(message: Message, state: FSMContext):
    """Manzil kiritishni bekor qilish."""
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    await state.clear()
    await message.answer(
        t("cancelled", lang),
        reply_markup=get_main_menu_keyboard(lang)
    )


@router.message(LocationStates.waiting_address_text, F.text)
async def process_address_text(message: Message, state: FSMContext):
    """Yozma manzil qabul qilindi."""
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    address = message.text.strip()

    if len(address) < 3:
        await message.answer(t("invalid_address", lang))
        return

    await state.update_data(address_text=address)
    await state.set_state(LocationStates.waiting_location)
    await message.answer(
        t("send_location", lang),
        reply_markup=get_location_keyboard(lang)
    )


@router.message(LocationStates.waiting_address_text)
async def invalid_address_text(message: Message, state: FSMContext):
    """Matn emas boshqa narsa yuborilganda."""
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    await message.answer(t("text_only", lang))


@router.message(LocationStates.waiting_location, F.location)
async def process_location(message: Message, state: FSMContext):
    """Telegram geolokatsiya yuborildi."""
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"

    lat = message.location.latitude
    lon = message.location.longitude
    data = await state.get_data()
    address_text = data.get("address_text", "")

    # Bazaga manzil va koordinatalarni saqlash
    await update_user_location(
        telegram_id=message.from_user.id,
        address_text=address_text,
        latitude=lat,
        longitude=lon
    )

    await state.clear()
    msg_text = f"{t('address_saved', lang)}\n\n{address_text}" if address_text else t("address_saved", lang)
    await message.answer(
        msg_text,
        reply_markup=get_main_menu_keyboard(lang)
    )


@router.message(LocationStates.waiting_location)
async def invalid_location(message: Message, state: FSMContext):
    """Lokatsiya o'rniga boshqa narsa yuborilganda."""
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    await message.answer(
        t("location_only", lang),
        reply_markup=get_location_keyboard(lang)
    )


LOCATION_BUTTONS = {"📍 Адрес", "📍 Address"}
CANCEL_COMMANDS = {"❌ Отмена", "❌ Cancel"}

open_location_menu = handle_location_menu
callback_edit_address = cb_start_change_address
cancel_location_process = cancel_location_flow
cancel_location_callback = cancel_location_flow
process_address_text_invalid = invalid_address_text
process_location_success = process_location
process_location_invalid = invalid_location


