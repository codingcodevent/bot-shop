from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from keyboards.admin_kb import get_admin_keyboard
from keyboards.reply_kb import get_main_menu_keyboard
from database.models import get_user
from utils.filters import IsAdmin

router = Router(name="admin_menu")


@router.message(Command("admin"), IsAdmin())
async def cmd_admin(message: Message, state: FSMContext):
    """Admin panelni ochish."""
    await state.clear()
    await message.answer(
        "🛠 <b>Admin Panel</b>\n\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )


@router.message(Command("admin"))
async def cmd_admin_denied(message: Message):
    """Admin huquqi bo'lmagan foydalanuvchi uchun."""
    await message.answer("⛔ Sizda admin huquqi yo'q!")


@router.message(IsAdmin(), F.text.in_({"🔙 Chiqish", "🔙 Orqaga"}))
async def admin_exit(message: Message, state: FSMContext):
    """Admin paneldan chiqish va foydalanuvchi asosiy menyusiga qaytish."""
    await state.clear()
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    await message.answer(
        "Asosiy menyuga qaytdingiz.",
        reply_markup=get_main_menu_keyboard(lang)
    )
