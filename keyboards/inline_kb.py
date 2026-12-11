from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from utils.i18n import t


def get_language_keyboard() -> InlineKeyboardMarkup:
    """Til tanlash inline tugmalari."""
    keyboard = [
        [
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
            InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_categories_keyboard(categories: list[dict], lang: str = "ru") -> InlineKeyboardMarkup:
    """Kategoriyalar ro'yxati inline tugmalari."""
    keyboard = []
    for cat in categories:
        name = cat.get(f"name_{lang}") or cat.get("name_ru") or cat.get("name_en") or "Category"
        keyboard.append([
            InlineKeyboardButton(
                text=f"📁 {name}",
                callback_data=f"cat:{cat['id']}"
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_products_keyboard(
    products: list[dict],
    category_id: int,
    page: int,
    total_pages: int,
    lang: str = "ru"
) -> InlineKeyboardMarkup:
    """Kategoriya ichidagi mahsulotlar ro'yxati va sahifalash (pagination)."""
    keyboard = []

    # Mahsulotlar tugmalari
    for prod in products:
        name = prod.get(f"name_{lang}") or prod.get("name_ru") or prod.get("name_en") or "Product"
        price = prod.get("price_stars", 0)
        keyboard.append([
            InlineKeyboardButton(
                text=f"🛍 {name} — ⭐ {price}",
                callback_data=f"prod:{prod['id']}"
            )
        ])

    # Sahifalash tugmalari (Pagination)
    nav_buttons = []
    if page > 1:
        nav_buttons.append(
            InlineKeyboardButton(
                text=t("page_prev", lang),
                callback_data=f"cat_page:{category_id}:{page - 1}"
            )
        )
    if page < total_pages:
        nav_buttons.append(
            InlineKeyboardButton(
                text=t("page_next", lang),
                callback_data=f"cat_page:{category_id}:{page + 1}"
            )
        )

    if nav_buttons:
        keyboard.append(nav_buttons)

    # Kategoriyalarga qaytish tugmasi
    keyboard.append([
        InlineKeyboardButton(
            text=f"⬅️ {t('back_to_categories', lang)}",
            callback_data="back_to_categories"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_product_card_keyboard(product: dict, lang: str = "ru") -> InlineKeyboardMarkup:
    """Mahsulot kartochkasi tugmalari: Sotib olish va Orqaga."""
    price = product.get("price_stars", 0)
    category_id = product.get("category_id")
    buy_text = t("buy_stars_btn", lang, price=price)

    keyboard = [
        [
            InlineKeyboardButton(
                text=buy_text,
                callback_data=f"buy_stars:{product['id']}"
            )
        ],
        [
            InlineKeyboardButton(
                text=f"⬅️ {t('back', lang)}",
                callback_data=f"cat:{category_id}"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_profile_keyboard(lang: str = "ru") -> InlineKeyboardMarkup:
    """Profil tahrirlash inline tugmalari."""
    keyboard = [
        [
            InlineKeyboardButton(
                text=t("edit_first_name", lang),
                callback_data="edit_first_name"
            ),
            InlineKeyboardButton(
                text=t("edit_last_name", lang),
                callback_data="edit_last_name"
            ),
        ],
        [
            InlineKeyboardButton(
                text=t("edit_address", lang),
                callback_data="edit_address"
            ),
        ],
        [
            InlineKeyboardButton(
                text=t("change_language", lang),
                callback_data="change_language"
            ),
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_location_view_keyboard(
    lang: str = "ru",
    latitude: float | None = None,
    longitude: float | None = None
) -> InlineKeyboardMarkup:
    """Manzil ko'rish oynasidagi inline tugma."""
    keyboard = [
        [
            InlineKeyboardButton(
                text=t("change_address", lang),
                callback_data="change_address"
            )
        ]
    ]
    if latitude is not None and longitude is not None:
        keyboard.append([
            InlineKeyboardButton(
                text="🗺 Google Maps",
                url=f"https://www.google.com/maps?q={latitude},{longitude}"
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# Moslik uchun alias
get_address_keyboard = get_location_view_keyboard

