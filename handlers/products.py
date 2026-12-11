import math
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.models import get_user, get_categories, get_category, get_products, get_product
from keyboards.inline_kb import (
    get_categories_keyboard,
    get_products_keyboard,
    get_product_card_keyboard
)
from utils.i18n import t

router = Router(name="products")
PAGE_SIZE = 5


async def _get_user_lang(user_id: int) -> str:
    user = await get_user(user_id)
    return user.get("language", "ru") if user else "ru"


@router.message(F.text.in_({"🛍 Товары", "🛍 Products"}))
async def handle_products_menu(message: Message, state: FSMContext):
    """Asosiy menyudan 'Tovarlar' bosilganda kategoriyalar ro'yxatini chiqarish."""
    await state.clear()
    lang = await _get_user_lang(message.from_user.id)
    categories = await get_categories(active_only=True)

    if not categories:
        await message.answer(t("categories_empty", lang))
        return

    await message.answer(
        t("categories_title", lang),
        reply_markup=get_categories_keyboard(categories, lang)
    )


@router.callback_query(F.data == "back_to_categories")
async def cb_back_to_categories(callback: CallbackQuery):
    """Kategoriyalar ro'yxatiga qaytish."""
    lang = await _get_user_lang(callback.from_user.id)
    categories = await get_categories(active_only=True)

    if not categories:
        await callback.message.edit_text(t("categories_empty", lang))
        await callback.answer()
        return

    # Agar xabar rasm bo'lsa, yangi xabar yuborish kerak bo'lishi mumkin
    try:
        await callback.message.edit_text(
            t("categories_title", lang),
            reply_markup=get_categories_keyboard(categories, lang)
        )
    except Exception:
        await callback.message.delete()
        await callback.message.answer(
            t("categories_title", lang),
            reply_markup=get_categories_keyboard(categories, lang)
        )

    await callback.answer()


@router.callback_query(F.data.startswith("cat:"))
async def cb_show_category_products(callback: CallbackQuery):
    """Kategoriya tanlanganda mahsulotlar 1-sahifasini ko'rsatish."""
    category_id = int(callback.data.split(":")[1])
    await _render_products_page(callback, category_id, page=1)


@router.callback_query(F.data.startswith("cat_page:"))
async def cb_paginate_products(callback: CallbackQuery):
    """Mahsulotlar sahifasini o'zgartirish (pagination)."""
    parts = callback.data.split(":")
    category_id = int(parts[1])
    page = int(parts[2])
    await _render_products_page(callback, category_id, page=page)


async def _render_products_page(callback: CallbackQuery, category_id: int, page: int):
    """Mahsulotlar sahifasini chizib beruvchi yordamchi funksiya."""
    lang = await _get_user_lang(callback.from_user.id)
    category = await get_category(category_id)

    offset = (page - 1) * PAGE_SIZE
    products, total = await get_products(category_id, active_only=True, offset=offset, limit=PAGE_SIZE)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))

    cat_name = ""
    if category:
        cat_name = category.get(f"name_{lang}") or category.get("name_ru") or category.get("name_en") or ""

    if not products:
        msg_text = f"📁 <b>{cat_name}</b>\n\n{t('no_products', lang)}"
        keyboard = get_products_keyboard([], category_id, 1, 1, lang)
    else:
        msg_text = f"📁 <b>{cat_name}</b>\n{t('choose_product', lang)} (Sahifa {page}/{total_pages}):"
        keyboard = get_products_keyboard(products, category_id, page, total_pages, lang)

    try:
        await callback.message.edit_text(msg_text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.delete()
        await callback.message.answer(msg_text, reply_markup=keyboard, parse_mode="HTML")

    await callback.answer()


@router.callback_query(F.data.startswith("prod:"))
async def cb_show_product_card(callback: CallbackQuery):
    """Mahsulot kartochkasini chiqarish."""
    product_id = int(callback.data.split(":")[1])
    lang = await _get_user_lang(callback.from_user.id)
    product = await get_product(product_id)

    if not product or not product.get("is_active"):
        await callback.answer(t("product_not_found", lang), show_alert=True)
        return

    name = product.get(f"name_{lang}") or product.get("name_ru") or product.get("name_en") or ""
    desc = product.get(f"description_{lang}") or product.get("description_ru") or product.get("description_en") or ""
    price = product.get("price_stars", 0)

    card_text = t(
        "product_card",
        lang,
        name=name,
        price=price,
        description=desc
    )
    keyboard = get_product_card_keyboard(product, lang)

    photo_file_id = product.get("photo_file_id")
    if photo_file_id:
        await callback.message.delete()
        await callback.message.answer_photo(
            photo=photo_file_id,
            caption=card_text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    else:
        try:
            await callback.message.edit_text(
                card_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
        except Exception:
            await callback.message.answer(
                card_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )

    await callback.answer()
