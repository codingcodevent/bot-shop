from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from database.models import get_user
from keyboards.reply_kb import get_main_menu_keyboard
from utils.i18n import t

router = Router(name="main_menu")


@router.message(F.text.in_({"🏠 Главное меню", "🏠 Main Menu", "Главное меню", "Main Menu"}))
async def cmd_main_menu(message: Message, state: FSMContext):
    """Asosiy menyuni ko'rsatish."""
    await state.clear()
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    await message.answer(
        t("select_menu_item", lang),
        reply_markup=get_main_menu_keyboard(lang)
    )


# Asosiy menyu bo'limlariga o'tish yordamchi funksiyalari
from handlers.products import handle_products_menu as main_menu_products
from handlers.profile import handle_profile_menu as main_menu_profile
from handlers.orders import handle_orders_menu as main_menu_orders
from handlers.location import handle_location_menu as main_menu_location

__all__ = [
    "router",
    "cmd_main_menu",
    "main_menu_products",
    "main_menu_profile",
    "main_menu_orders",
    "main_menu_location",
]

