from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from utils.i18n import t


def get_main_menu_keyboard(lang: str = "ru") -> ReplyKeyboardMarkup:
    """Asosiy menyu (4 ta Reply tugma)."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t("menu_products", lang)),
                KeyboardButton(text=t("menu_profile", lang)),
            ],
            [
                KeyboardButton(text=t("menu_orders", lang)),
                KeyboardButton(text=t("menu_location", lang)),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder=t("select_menu_item", lang),
    )


def get_contact_keyboard(lang: str = "ru") -> ReplyKeyboardMarkup:
    """Kontakt ulashish tugmasi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text=t("share_contact_btn", lang),
                    request_contact=True,
                )
            ],
            [
                KeyboardButton(text=t("cancel", lang))
            ],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def get_location_keyboard(lang: str = "ru") -> ReplyKeyboardMarkup:
    """Lokatsiya yuborish tugmasi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text=t("send_location_btn", lang),
                    request_location=True,
                )
            ],
            [
                KeyboardButton(text=t("cancel", lang))
            ],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def get_cancel_keyboard(lang: str = "ru") -> ReplyKeyboardMarkup:
    """Bekor qilish Reply tugmasi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t("cancel", lang))]
        ],
        resize_keyboard=True,
    )


def get_remove_keyboard() -> ReplyKeyboardRemove:
    """Klaviatirani olib tashlash."""
    return ReplyKeyboardRemove()


# Moslik uchun aliaslar
get_main_keyboard = get_main_menu_keyboard
get_cancel_reply_keyboard = get_cancel_keyboard

