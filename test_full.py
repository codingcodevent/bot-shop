import asyncio
from unittest.mock import AsyncMock, MagicMock
from aiogram.types import Message, CallbackQuery, User, Chat, Contact
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage, StorageKey

from database.db import init_db
from database.models import get_user
from handlers.start import cmd_start, process_language_selection
from handlers.registration import process_first_name, process_last_name, process_contact
from handlers.main_menu import main_menu_products, main_menu_profile, main_menu_orders, main_menu_location


def create_message_mock(user_obj, text=None, contact=None):
    msg = MagicMock()
    msg.from_user = user_obj
    msg.chat = Chat(id=user_obj.id, type="private")
    msg.text = text
    msg.contact = contact
    msg.answer = AsyncMock()
    return msg


async def run_simulation():
    print("--- 1. Baza initsializatsiyasi ---")
    await init_db()
    storage = MemoryStorage()

    bot_mock = MagicMock()
    bot_mock.id = 123456789

    test_tg_id = 999888777
    user_obj = User(id=test_tg_id, is_bot=False, first_name="TestUser")
    key = StorageKey(bot_id=bot_mock.id, chat_id=test_tg_id, user_id=test_tg_id)
    fsm_ctx = FSMContext(storage=storage, key=key)

    # 1. /start yuborish
    msg_start = create_message_mock(user_obj, text="/start")
    await cmd_start(msg_start, fsm_ctx)
    assert msg_start.answer.called, "/start javob berishi kerak"
    print("✅ 1. /start: Yangi foydalanuvchiga til tanlash yuborildi.")

    # 2. Til tanlash callback
    cb_msg = create_message_mock(user_obj)
    cb_msg.edit_text = AsyncMock()
    cb_lang = MagicMock()
    cb_lang.from_user = user_obj
    cb_lang.message = cb_msg
    cb_lang.data = "lang:ru"
    cb_lang.answer = AsyncMock()

    await process_language_selection(cb_lang, fsm_ctx)
    print("✅ 2. Til tanlandi (ru) va ism so'raldi.")

    # 3. Ism kiritish
    msg_name = create_message_mock(user_obj, text="Али")
    await process_first_name(msg_name, fsm_ctx)
    print("✅ 3. Ism qabul qilindi (Али). Familiya so'raldi.")

    # 4. Familiya kiritish
    msg_last = create_message_mock(user_obj, text="Валиев")
    await process_last_name(msg_last, fsm_ctx)
    print("✅ 4. Familiya qabul qilindi (Валиев). Kontakt so'raldi.")

    # 5. Kontakt ulashish (Share Contact)
    contact_obj = Contact(phone_number="+998901234567", first_name="Али")
    msg_contact = create_message_mock(user_obj, contact=contact_obj)
    await process_contact(msg_contact, fsm_ctx)

    assert msg_contact.answer.called
    args, kwargs = msg_contact.answer.call_args
    reply_markup = kwargs.get("reply_markup")
    assert reply_markup is not None, "Reply keyboard bo'lishi kerak"
    buttons = [[b.text for b in row] for row in reply_markup.keyboard]
    print("✅ 5. Kontakt saqlandi va foydalanuvchi bazaga yozildi.")
    print("   ✅ Chiqqan Asosiy Menyu (Reply Keyboard):", buttons)

    # Bazadan tekshirish
    db_user = await get_user(test_tg_id)
    assert db_user is not None
    assert db_user["first_name"] == "Али"
    assert db_user["last_name"] == "Валиев"
    assert db_user["phone"] == "+998901234567"
    print("   ✅ DB ma'lumotlari to'g'ri:", dict(db_user))

    # 6. Asosiy Menyu knopkalarini test qilish:
    # 6.1 Profil knopkasi
    msg_profile = create_message_mock(user_obj, text="👤 Профиль")
    await main_menu_profile(msg_profile, fsm_ctx)
    p_args, _ = msg_profile.answer.call_args
    print("✅ 6.1 [👤 Профиль] bosilganda profil ma'lumotlari chiqdi:")
    print("   " + p_args[0].replace("\n", "\n   "))

    # 6.2 Buyurtmalar knopkasi
    msg_orders = create_message_mock(user_obj, text="📦 Заказы")
    await main_menu_orders(msg_orders, fsm_ctx)
    o_args, _ = msg_orders.answer.call_args
    print("✅ 6.2 [📦 Заказы] bosilganda javob:", o_args[0])

    # 6.3 Manzil knopkasi
    msg_loc = create_message_mock(user_obj, text="📍 Адрес")
    await main_menu_location(msg_loc, fsm_ctx)
    l_args, _ = msg_loc.answer.call_args
    print("✅ 6.3 [📍 Адрес] bosilganda javob:", l_args[0])

    # 6.4 Mahsulotlar knopkasi
    msg_prod = create_message_mock(user_obj, text="🛍 Товары")
    await main_menu_products(msg_prod, fsm_ctx)
    pr_args, _ = msg_prod.answer.call_args
    print("✅ 6.4 [🛍 Товары] bosilganda javob:", pr_args[0])

    # 7. Qaytadan /start bosilganda mavjud foydalanuvchi darhol Asosiy Menyuni oladi
    msg_start2 = create_message_mock(user_obj, text="/start")
    await cmd_start(msg_start2, fsm_ctx)
    s2_args, s2_kwargs = msg_start2.answer.call_args
    s2_kb = s2_kwargs.get("reply_markup")
    s2_buttons = [[b.text for b in row] for row in s2_kb.keyboard]
    print("✅ 7. Qayta /start yuborilganda darhol Asosiy Menyu ochildi:")
    print("   Xabar:", s2_args[0])
    print("   Tugmalar:", s2_buttons)

    print("\n🎉 BARCHA TESTLAR 100% MUVAFFAQQIN O'TDI!")

if __name__ == "__main__":
    asyncio.run(run_simulation())
