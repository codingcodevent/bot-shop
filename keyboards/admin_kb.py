from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)


def get_admin_keyboard() -> ReplyKeyboardMarkup:
    """Admin panel asosiy Reply Keyboard."""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="📁 Kategoriyalar"),
                KeyboardButton(text="📦 Mahsulotlar"),
            ],
            [
                KeyboardButton(text="📋 Buyurtmalar"),
                KeyboardButton(text="📊 Statistika"),
            ],
            [
                KeyboardButton(text="📈 Diagrammalar"),
                KeyboardButton(text="🔙 Chiqish"),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Admin Panel — Bo'limni tanlang"
    )
    return keyboard


def get_charts_inline_keyboard() -> InlineKeyboardMarkup:
    """Admin panel diagrammalar bo'limi uchun inline tugmalar."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="👥 Foydalanuvchilar (7 kun)",
                    callback_data="adm_chart:users_7d"
                ),
                InlineKeyboardButton(
                    text="📅 Foydalanuvchilar (30 kun)",
                    callback_data="adm_chart:users_30d"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📈 Buyurtmalar (7 kun)",
                    callback_data="adm_chart:orders_7d"
                ),
                InlineKeyboardButton(
                    text="🕐 Bugungi (soatbay)",
                    callback_data="adm_chart:hourly_orders"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="⭐ Oylik daromad (30 kun)",
                    callback_data="adm_chart:monthly_revenue"
                ),
                InlineKeyboardButton(
                    text="🥧 Kategoriyalar",
                    callback_data="adm_chart:categories"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📊 Umumiy diagramma (Hammasi)",
                    callback_data="adm_chart:overview"
                ),
            ],
        ]
    )


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Bekor qilish tugmasi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ Bekor qilish")],
        ],
        resize_keyboard=True,
    )


def get_confirm_keyboard() -> ReplyKeyboardMarkup:
    """Tasdiqlash tugmalari."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="✅ Saqlash"),
                KeyboardButton(text="❌ Bekor qilish"),
            ],
        ],
        resize_keyboard=True,
    )


def get_remove_keyboard() -> ReplyKeyboardRemove:
    """Keyboardni olib tashlash."""
    return ReplyKeyboardRemove()
