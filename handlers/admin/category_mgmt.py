from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database.models import (
    get_categories, create_category, toggle_category, delete_category
)
from handlers.states import AdminCategoryStates
from keyboards.admin_kb import get_admin_keyboard, get_cancel_keyboard, get_confirm_keyboard
from utils.filters import IsAdmin

router = Router(name="category_mgmt")


@router.message(IsAdmin(), F.text == "📁 Kategoriyalar")
async def show_categories_mgmt(message: Message, state: FSMContext):
    """Kategoriyalar boshqaruvi menyusi."""
    await state.clear()
    categories = await get_categories(active_only=False)

    text = "📁 <b>Kategoriyalar boshqaruvi:</b>\n\n"
    if not categories:
        text += "Hozircha hech qanday kategoriya mavjud emas."
    else:
        for cat in categories:
            status = "✅ Faol" if cat.get("is_active") else "⏸ Nofaol"
            text += f"• #{cat['id']} | 🇷🇺 {cat['name_ru']} / 🇬🇧 {cat['name_en']} — {status}\n"

    # Inline tugmalar
    buttons = [
        [InlineKeyboardButton(text="➕ Yangi kategoriya qo'shish", callback_data="admin_add_category")]
    ]
    for cat in categories:
        status_btn = "⏸ O'chirish (Pause)" if cat.get("is_active") else "▶️ Yoqish"
        buttons.append([
            InlineKeyboardButton(text=f"📁 {cat['name_ru']}", callback_data="ignore"),
            InlineKeyboardButton(text=status_btn, callback_data=f"adm_toggle_cat:{cat['id']}"),
            InlineKeyboardButton(text="🗑", callback_data=f"adm_del_cat:{cat['id']}"),
        ])

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(IsAdmin(), F.data == "admin_add_category")
async def start_add_category(callback: CallbackQuery, state: FSMContext):
    """Kategoriya qo'shish jarayonini boshlash."""
    await state.set_state(AdminCategoryStates.name_ru)
    await callback.message.answer(
        "📁 <b>Yangi kategoriya</b>\n\n"
        "1. Kategoriya nomini <b>Rus tilida</b> kiriting (masalan: <code>Книги</code>):",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(AdminCategoryStates.name_ru, F.text == "❌ Bekor qilish")
@router.message(AdminCategoryStates.name_en, F.text == "❌ Bekor qilish")
@router.message(AdminCategoryStates.confirm, F.text == "❌ Bekor qilish")
async def cancel_add_category(message: Message, state: FSMContext):
    """Kategoriya qo'shishni bekor qilish."""
    await state.clear()
    await message.answer("❌ Bekor qilindi.", reply_markup=get_admin_keyboard())


@router.message(AdminCategoryStates.name_ru, F.text)
async def process_cat_name_ru(message: Message, state: FSMContext):
    """Ruscha nom qabul qilindi."""
    await state.update_data(name_ru=message.text.strip())
    await state.set_state(AdminCategoryStates.name_en)
    await message.answer(
        "2. Kategoriya nomini <b>Ingliz tilida</b> kiriting (masalan: <code>Books</code>):",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )


@router.message(AdminCategoryStates.name_en, F.text)
async def process_cat_name_en(message: Message, state: FSMContext):
    """Inglizcha nom qabul qilindi."""
    await state.update_data(name_en=message.text.strip())
    data = await state.get_data()

    await state.set_state(AdminCategoryStates.confirm)
    await message.answer(
        "📁 <b>Kategoriya ma'lumotlari:</b>\n\n"
        f"🇷🇺 Ruscha: <b>{data['name_ru']}</b>\n"
        f"🇬🇧 Inglizcha: <b>{data['name_en']}</b>\n\n"
        "Saqlashni tasdiqlaysizmi?",
        reply_markup=get_confirm_keyboard(),
        parse_mode="HTML"
    )


@router.message(AdminCategoryStates.confirm, F.text == "✅ Saqlash")
async def confirm_add_category(message: Message, state: FSMContext):
    """Kategoriyani bazaga saqlash."""
    data = await state.get_data()
    cat_id = await create_category(data["name_ru"], data["name_en"])
    await state.clear()

    await message.answer(
        f"✅ Kategoriya muvaffaqiyatli yaratildi!\n\n"
        f"📁 #{cat_id} — <b>{data['name_ru']}</b> / <b>{data['name_en']}</b>",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )


@router.callback_query(IsAdmin(), F.data.startswith("adm_toggle_cat:"))
async def cb_toggle_category(callback: CallbackQuery, state: FSMContext):
    """Kategoriya faolligini o'zgartirish."""
    cat_id = int(callback.data.split(":")[1])
    await toggle_category(cat_id)
    await callback.answer("Holat yangilandi!")
    await show_categories_mgmt(callback.message, state)


@router.callback_query(IsAdmin(), F.data.startswith("adm_del_cat:"))
async def cb_delete_category(callback: CallbackQuery):
    """Kategoriyani o'chirish."""
    cat_id = int(callback.data.split(":")[1])
    await delete_category(cat_id)
    await callback.answer("Kategoriya o'chirildi!", show_alert=True)
    await callback.message.delete()
