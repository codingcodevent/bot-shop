from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database.models import (
    get_categories, get_category, get_products, create_product, delete_product
)
from handlers.states import AdminProductStates
from keyboards.admin_kb import get_admin_keyboard, get_cancel_keyboard, get_confirm_keyboard
from utils.filters import IsAdmin

router = Router(name="product_mgmt")


@router.message(IsAdmin(), F.text == "📦 Mahsulotlar")
async def show_products_mgmt(message: Message, state: FSMContext):
    """Mahsulotlar boshqaruvi menyusi."""
    await state.clear()
    categories = await get_categories(active_only=False)

    if not categories:
        await message.answer(
            "⚠️ Hali birorta ham kategoriya yo'q!\n"
            "Avval kategoriya yarating.",
            reply_markup=get_admin_keyboard()
        )
        return

    buttons = [
        [InlineKeyboardButton(text="➕ Yangi mahsulot qo'shish", callback_data="admin_add_product")]
    ]
    for cat in categories:
        buttons.append([
            InlineKeyboardButton(
                text=f"📁 {cat['name_ru']} mahsulotlari",
                callback_data=f"adm_list_prods:{cat['id']}"
            )
        ])

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(
        "📦 <b>Mahsulotlar boshqaruvi:</b>\n"
        "Kategoriyani tanlang yoki yangi mahsulot qo'shing:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(IsAdmin(), F.data.startswith("adm_list_prods:"))
async def cb_list_category_products(callback: CallbackQuery):
    """Kategoriya ichidagi mahsulotlarni admin uchun ko'rsatish."""
    cat_id = int(callback.data.split(":")[1])
    category = await get_category(cat_id)
    prods, total = await get_products(cat_id, active_only=False, limit=50)

    cat_name = category['name_ru'] if category else ""
    text = f"📦 <b>{cat_name}</b> kategoriyasidagi mahsulotlar ({total} ta):\n\n"

    buttons = []
    if not prods:
        text += "Bu kategoriyada mahsulotlar yo'q."
    else:
        for p in prods:
            status = "✅" if p.get("is_active") else "⏸"
            text += f"• #{p['id']} | {p['name_ru']} — ⭐ {p['price_stars']} Stars {status}\n"
            buttons.append([
                InlineKeyboardButton(text=f"🛍 {p['name_ru']}", callback_data="ignore"),
                InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"adm_del_prod:{p['id']}:{cat_id}")
            ])

    buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin_back_to_products")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(IsAdmin(), F.data == "admin_back_to_products")
async def cb_admin_back_to_products(callback: CallbackQuery, state: FSMContext):
    """Mahsulotlar bosh menyusiga qaytish."""
    await callback.message.delete()
    await show_products_mgmt(callback.message, state)
    await callback.answer()


@router.callback_query(IsAdmin(), F.data.startswith("adm_del_prod:"))
async def cb_admin_delete_product(callback: CallbackQuery):
    """Mahsulotni o'chirish."""
    parts = callback.data.split(":")
    prod_id = int(parts[1])
    cat_id = int(parts[2])
    await delete_product(prod_id)
    await callback.answer("Mahsulot o'chirildi!", show_alert=True)
    # Ro'yxatni qayta ko'rsatish
    callback.data = f"adm_list_prods:{cat_id}"
    await cb_list_category_products(callback)


# ==================== YANGI MAHSULOT QO'SHISH (FSM) ====================

@router.callback_query(IsAdmin(), F.data == "admin_add_product")
async def start_add_product(callback: CallbackQuery, state: FSMContext):
    """Mahsulot qo'shishni boshlash — kategoriya tanlash."""
    categories = await get_categories(active_only=True)
    if not categories:
        await callback.answer("Avval faol kategoriya yarating!", show_alert=True)
        return

    buttons = []
    for cat in categories:
        buttons.append([
            InlineKeyboardButton(
                text=f"📁 {cat['name_ru']} / {cat['name_en']}",
                callback_data=f"adm_sel_cat:{cat['id']}"
            )
        ])
    buttons.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="adm_cancel_product")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    await state.set_state(AdminProductStates.category)
    await callback.message.answer(
        "➕ <b>Yangi mahsulot qo'shish</b>\n\n"
        "1-bosqich: Mahsulot qaysi kategoriyaga tegishli?",
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(AdminProductStates.category, F.data == "adm_cancel_product")
async def cancel_product_callback(callback: CallbackQuery, state: FSMContext):
    """Bekor qilish."""
    await state.clear()
    await callback.message.answer("❌ Bekor qilindi.", reply_markup=get_admin_keyboard())
    await callback.answer()


@router.callback_query(AdminProductStates.category, F.data.startswith("adm_sel_cat:"))
async def process_prod_category(callback: CallbackQuery, state: FSMContext):
    """Kategoriya tanlandi -> Ruscha nom so'raladi."""
    cat_id = int(callback.data.split(":")[1])
    category = await get_category(cat_id)

    await state.update_data(category_id=cat_id, category_name=category['name_ru'])
    await state.set_state(AdminProductStates.name_ru)

    await callback.message.answer(
        f"📁 Kategoriya: <b>{category['name_ru']}</b>\n\n"
        "2-bosqich: Mahsulot nomini <b>Rus tilida</b> kiriting:",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(AdminProductStates.name_ru, F.text == "❌ Bekor qilish")
@router.message(AdminProductStates.name_en, F.text == "❌ Bekor qilish")
@router.message(AdminProductStates.description_ru, F.text == "❌ Bekor qilish")
@router.message(AdminProductStates.description_en, F.text == "❌ Bekor qilish")
@router.message(AdminProductStates.price_stars, F.text == "❌ Bekor qilish")
@router.message(AdminProductStates.photo, F.text == "❌ Bekor qilish")
@router.message(AdminProductStates.confirm, F.text == "❌ Bekor qilish")
async def cancel_add_product_msg(message: Message, state: FSMContext):
    """Matnli bekor qilish."""
    await state.clear()
    await message.answer("❌ Bekor qilindi.", reply_markup=get_admin_keyboard())


@router.message(AdminProductStates.name_ru, F.text)
async def process_prod_name_ru(message: Message, state: FSMContext):
    """Ruscha nom kiritildi -> Inglizcha nom."""
    await state.update_data(name_ru=message.text.strip())
    await state.set_state(AdminProductStates.name_en)
    await message.answer(
        "3-bosqich: Mahsulot nomini <b>Ingliz tilida</b> kiriting:",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )


@router.message(AdminProductStates.name_en, F.text)
async def process_prod_name_en(message: Message, state: FSMContext):
    """Inglizcha nom kiritildi -> Ruscha tavsif."""
    await state.update_data(name_en=message.text.strip())
    await state.set_state(AdminProductStates.description_ru)
    await message.answer(
        "4-bosqich: Mahsulot tavsifini <b>Rus tilida</b> kiriting:",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )


@router.message(AdminProductStates.description_ru, F.text)
async def process_prod_desc_ru(message: Message, state: FSMContext):
    """Ruscha tavsif kiritildi -> Inglizcha tavsif."""
    await state.update_data(description_ru=message.text.strip())
    await state.set_state(AdminProductStates.description_en)
    await message.answer(
        "5-bosqich: Mahsulot tavsifini <b>Ingliz tilida</b> kiriting:",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )


@router.message(AdminProductStates.description_en, F.text)
async def process_prod_desc_en(message: Message, state: FSMContext):
    """Inglizcha tavsif kiritildi -> Telegram Stars narxi."""
    await state.update_data(description_en=message.text.strip())
    await state.set_state(AdminProductStates.price_stars)
    await message.answer(
        "6-bosqich: Mahsulot narxini <b>Telegram Stars (⭐)</b> da kiriting (butun son):\n"
        "Masalan: <code>150</code>",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )


@router.message(AdminProductStates.price_stars, F.text)
async def process_prod_price_stars(message: Message, state: FSMContext):
    """Stars narxi kiritildi -> Rasm so'raladi."""
    try:
        price = int(message.text.strip())
        if price <= 0:
            raise ValueError
    except ValueError:
        await message.answer("⚠️ Iltimos, musbat butun son kiriting (masalan: 100):")
        return

    await state.update_data(price_stars=price)
    await state.set_state(AdminProductStates.photo)
    await message.answer(
        "7-bosqich: Mahsulot rasmini yuboring (yoki rasmsiz qoldirish uchun <code>o'tkazish</code> deb yozing):",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )


@router.message(AdminProductStates.photo, F.photo)
async def process_prod_photo(message: Message, state: FSMContext):
    """Rasm yuborildi -> Tasdiqlash."""
    photo_id = message.photo[-1].file_id
    await state.update_data(photo_file_id=photo_id)
    await _show_product_confirmation(message, state, photo_id)


@router.message(AdminProductStates.photo, F.text.in_({"o'tkazish", "otkazish", "skip"}))
async def process_prod_skip_photo(message: Message, state: FSMContext):
    """Rasmsiz saqlash."""
    await state.update_data(photo_file_id=None)
    await _show_product_confirmation(message, state, None)


async def _show_product_confirmation(message: Message, state: FSMContext, photo_id: str | None):
    """Mahsulotni tasdiqlash xabarini ko'rsatish."""
    data = await state.get_data()
    await state.set_state(AdminProductStates.confirm)

    caption = (
        "➕ <b>Mahsulot ma'lumotlari:</b>\n\n"
        f"📁 Kategoriya: <b>{data['category_name']}</b>\n"
        f"🇷🇺 Nomi (RU): <b>{data['name_ru']}</b>\n"
        f"🇬🇧 Nomi (EN): <b>{data['name_en']}</b>\n"
        f"📝 Tavsif (RU): {data['description_ru']}\n"
        f"📝 Tavsif (EN): {data['description_en']}\n"
        f"💰 Narxi: ⭐ <b>{data['price_stars']} Stars</b>\n\n"
        "Saqlashni tasdiqlaysizmi?"
    )

    if photo_id:
        await message.answer_photo(
            photo=photo_id,
            caption=caption,
            reply_markup=get_confirm_keyboard(),
            parse_mode="HTML"
        )
    else:
        await message.answer(
            caption,
            reply_markup=get_confirm_keyboard(),
            parse_mode="HTML"
        )


@router.message(AdminProductStates.confirm, F.text == "✅ Saqlash")
async def confirm_add_product(message: Message, state: FSMContext):
    """Mahsulotni bazaga kiritish."""
    data = await state.get_data()
    prod_id = await create_product(
        category_id=data["category_id"],
        name_ru=data["name_ru"],
        name_en=data["name_en"],
        description_ru=data["description_ru"],
        description_en=data["description_en"],
        price_stars=data["price_stars"],
        photo_file_id=data.get("photo_file_id")
    )
    await state.clear()

    await message.answer(
        f"✅ Mahsulot muvaffaqiyatli saqlandi!\n\n"
        f"🛍 #{prod_id} — <b>{data['name_ru']}</b> (⭐ {data['price_stars']} Stars)",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )
