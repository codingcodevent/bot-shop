import re
from aiogram.filters import BaseFilter
from aiogram.types import Message
from config import ADMIN_IDS
from database.models import is_admin as db_is_admin


class IsValidName(BaseFilter):
    """Filter that checks if the message text is a valid name."""

    async def __call__(self, message: Message) -> bool:
        if not message.text:
            return False
        name = message.text.strip()
        return bool(re.match(r"^[a-zA-Zа-яА-ЯёЁ\u0400-\u04FF\s'\-]{2,50}$", name))


class IsAdmin(BaseFilter):
    """Filter that checks if the user is an admin."""

    async def __call__(self, message: Message) -> bool:
        telegram_id = message.from_user.id
        if telegram_id in ADMIN_IDS:
            return True
        return await db_is_admin(telegram_id)
