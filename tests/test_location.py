import asyncio
import os
import unittest
from unittest.mock import AsyncMock, MagicMock

# Environment setup
os.environ["BOT_TOKEN"] = "123456789:TEST_BOT_TOKEN_FOR_UNITTESTS"

from database.db import init_db, DB_PATH
from database.models import get_user, create_user, update_user_location
from handlers.states import LocationStates
from handlers.location import (
    open_location_menu,
    callback_edit_address,
    cancel_location_process,
    cancel_location_callback,
    process_address_text,
    process_address_text_invalid,
    process_location_success,
    process_location_invalid,
    LOCATION_BUTTONS,
    CANCEL_COMMANDS,
)
from keyboards.reply_kb import (
    get_location_keyboard,
    get_cancel_reply_keyboard,
    get_main_menu_keyboard,
)
from keyboards.inline_kb import get_address_keyboard
from utils.i18n import t


class FakeFSMContext:
    """Mock FSMContext for testing."""
    def __init__(self, initial_state=None, initial_data=None):
        self._state = initial_state
        self._data = initial_data or {}

    async def get_state(self):
        return self._state

    async def set_state(self, state):
        self._state = state

    async def get_data(self):
        return dict(self._data)

    async def update_data(self, **kwargs):
        self._data.update(kwargs)

    async def clear(self):
        self._state = None
        self._data = {}


class TestStage7Location(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        # Clean DB for testing
        if os.path.exists(DB_PATH):
            try:
                os.remove(DB_PATH)
            except Exception:
                pass
        await init_db()

    async def test_location_keyboards(self):
        """Test keyboards used in Location stage."""
        # 1. Location request reply keyboard
        loc_kb_ru = get_location_keyboard("ru")
        self.assertTrue(loc_kb_ru.keyboard[0][0].request_location)
        self.assertEqual(loc_kb_ru.keyboard[0][0].text, t("send_location_btn", "ru"))
        self.assertEqual(loc_kb_ru.keyboard[1][0].text, t("cancel", "ru"))

        loc_kb_en = get_location_keyboard("en")
        self.assertTrue(loc_kb_en.keyboard[0][0].request_location)
        self.assertEqual(loc_kb_en.keyboard[0][0].text, t("send_location_btn", "en"))
        self.assertEqual(loc_kb_en.keyboard[1][0].text, t("cancel", "en"))

        # 2. Cancel reply keyboard
        cancel_kb_ru = get_cancel_reply_keyboard("ru")
        self.assertEqual(cancel_kb_ru.keyboard[0][0].text, t("cancel", "ru"))

        # 3. Address inline keyboard
        addr_kb = get_address_keyboard("ru", latitude=41.311081, longitude=69.240562)
        self.assertEqual(addr_kb.inline_keyboard[0][0].text, t("change_address", "ru"))
        self.assertIn(addr_kb.inline_keyboard[0][0].callback_data, ("change_address", "profile:edit_address"))
        # Google Maps link
        self.assertEqual(len(addr_kb.inline_keyboard), 2)
        self.assertIn("google.com/maps", addr_kb.inline_keyboard[1][0].url)

    async def test_open_location_when_no_address(self):
        """LO1 -> LO3: Agar manzil bo'lmasa, manzil so'raladi va waiting_address_text ga o'tiladi."""
        # Yangi foydalanuvchi yaratish (manzilsiz)
        user_id = 111111111
        await create_user(user_id, "Ali", "Valiyev", "+998901234567", "ru")

        msg = MagicMock()
        msg.from_user.id = user_id
        msg.from_user.first_name = "Ali"
        msg.from_user.last_name = "Valiyev"
        msg.text = "📍 Адрес"
        msg.answer = AsyncMock()

        state = FakeFSMContext()

        await open_location_menu(msg, state)

        # State waiting_address_text bo'lishi kerak
        self.assertEqual(await state.get_state(), LocationStates.waiting_address_text)
        # no_address va enter_address_text yuborilgan
        msg.answer.assert_called_once()
        sent_text = msg.answer.call_args[0][0]
        self.assertIn(t("no_address", "ru"), sent_text)
        self.assertIn(t("enter_address_text", "ru"), sent_text)

    async def test_open_location_when_has_address(self):
        """LO1 -> LO2 -> LO4: Agar manzil bo'lsa, joriy manzil va [📍 Manzilni o'zgartirish] ko'rsatiladi."""
        user_id = 222222222
        await create_user(user_id, "Bobur", "Karimov", "+998907654321", "en")
        await update_user_location(user_id, "Tashkent, Chilonzor 9", 41.2858, 69.2038)

        msg = MagicMock()
        msg.from_user.id = user_id
        msg.from_user.first_name = "Bobur"
        msg.from_user.last_name = "Karimov"
        msg.text = "📍 Address"
        msg.answer = AsyncMock()
        msg.answer_location = AsyncMock()

        state = FakeFSMContext()

        await open_location_menu(msg, state)

        # State bo'sh bo'lishi kerak (kiritish holatiga kirmaydi)
        self.assertIsNone(await state.get_state())
        # Xaritada koordinata yuboriladi
        msg.answer_location.assert_called_once_with(latitude=41.2858, longitude=69.2038)
        # Joriy manzil matni yuboriladi
        msg.answer.assert_called_once()
        sent_text = msg.answer.call_args[0][0]
        self.assertIn("Tashkent, Chilonzor 9", sent_text)

    async def test_callback_edit_address(self):
        """LO4 -> LO3: [📍 Manzilni o'zgartirish] bosilganda waiting_address_text ga o'tadi."""
        user_id = 333333333
        await create_user(user_id, "Jasur", "Umarov", "+998901112233", "ru")

        cb = MagicMock()
        cb.from_user.id = user_id
        cb.data = "change_address"
        cb.answer = AsyncMock()
        cb.message.answer = AsyncMock()

        state = FakeFSMContext()

        await callback_edit_address(cb, state)

        cb.answer.assert_called_once()
        self.assertEqual(await state.get_state(), LocationStates.waiting_address_text)
        cb.message.answer.assert_called_once()
        sent_text = cb.message.answer.call_args[0][0]
        self.assertIn(t("enter_address_text", "ru"), sent_text)

    async def test_process_address_text_valid(self):
        """LO5 -> LO6: Yozma manzil qabul qilindi, endi Telegram lokatsiyasi so'raladi."""
        user_id = 444444444
        await create_user(user_id, "Sardor", "Toshmatov", "+998933334455", "ru")

        msg = MagicMock()
        msg.from_user.id = user_id
        msg.text = "Toshkent shahar, Yunusobod tumani, 4-mavze"
        msg.answer = AsyncMock()

        state = FakeFSMContext(
            initial_state=LocationStates.waiting_address_text,
            initial_data={"language": "ru"}
        )

        await process_address_text(msg, state)

        # Holat waiting_location ga o'tdi
        self.assertEqual(await state.get_state(), LocationStates.waiting_location)
        data = await state.get_data()
        self.assertEqual(data.get("address_text"), "Toshkent shahar, Yunusobod tumani, 4-mavze")

        # Lokatsiya so'rash xabari va tugmasi yuborildi
        msg.answer.assert_called_once()
        sent_text = msg.answer.call_args[0][0]
        self.assertIn(t("send_location", "ru"), sent_text)
        kb = msg.answer.call_args[1]["reply_markup"]
        self.assertTrue(kb.keyboard[0][0].request_location)

    async def test_process_address_text_too_short(self):
        """Yozma manzil juda qisqa bo'lsa (< 3 belgi), qayta kiritish so'raladi."""
        user_id = 444444444
        await create_user(user_id, "Sardor", "Toshmatov", "+998933334455", "ru")

        msg = MagicMock()
        msg.from_user.id = user_id
        msg.text = "Ab"
        msg.answer = AsyncMock()

        state = FakeFSMContext(
            initial_state=LocationStates.waiting_address_text,
            initial_data={"language": "ru"}
        )

        await process_address_text(msg, state)

        # Holat o'zgarmasligi kerak
        self.assertEqual(await state.get_state(), LocationStates.waiting_address_text)
        msg.answer.assert_called_once()
        sent_text = msg.answer.call_args[0][0]
        self.assertIn(t("invalid_address", "ru"), sent_text)

    async def test_message_filtering_in_waiting_address_text(self):
        """
        Xabar filtrlash: Yozma manzil bosqichida faqat matn qabul qilinadi.
        Rasm/stiker/audio yuborilsa rad etiladi.
        """
        user_id = 555555555
        await create_user(user_id, "Nodir", "Alimov", "+998905556677", "ru")

        msg = MagicMock()
        msg.from_user.id = user_id
        # Text yo'q, masalan photo yuborildi
        msg.text = None
        msg.photo = [MagicMock()]
        msg.answer = AsyncMock()

        state = FakeFSMContext(
            initial_state=LocationStates.waiting_address_text,
            initial_data={"language": "ru"}
        )

        await process_address_text_invalid(msg, state)

        # Holat waiting_address_text da qolishi kerak
        self.assertEqual(await state.get_state(), LocationStates.waiting_address_text)
        msg.answer.assert_called_once()
        sent_text = msg.answer.call_args[0][0]
        self.assertIn(t("text_only", "ru"), sent_text)

    async def test_process_location_success(self):
        """
        LO7 -> LO8 -> LO10: Lokatsiya yuborildi, DB ga saqlanadi va Asosiy Menyu ko'rsatiladi.
        """
        user_id = 666666666
        await create_user(user_id, "Dilshod", "Ergashev", "+998908889900", "ru")

        msg = MagicMock()
        msg.from_user.id = user_id
        msg.location = MagicMock(latitude=41.311081, longitude=69.240562)
        msg.answer = AsyncMock()

        state = FakeFSMContext(
            initial_state=LocationStates.waiting_location,
            initial_data={
                "language": "ru",
                "address_text": "Toshkent, Amir Temur ko'chasi 15"
            }
        )

        await process_location_success(msg, state)

        # Holat clear qilingan bo'lishi kerak
        self.assertIsNone(await state.get_state())

        # DB tekshirish
        user = await get_user(user_id)
        self.assertEqual(user["address_text"], "Toshkent, Amir Temur ko'chasi 15")
        self.assertAlmostEqual(user["latitude"], 41.311081, places=5)
        self.assertAlmostEqual(user["longitude"], 69.240562, places=5)

        # Muvaffaqiyat xabari va Asosiy menyu klaviaturasi
        msg.answer.assert_called_once()
        sent_text = msg.answer.call_args[0][0]
        self.assertIn(t("address_saved", "ru"), sent_text)
        self.assertIn("Toshkent, Amir Temur ko'chasi 15", sent_text)
        kb = msg.answer.call_args[1]["reply_markup"]
        self.assertEqual(kb.keyboard[0][0].text, t("menu_products", "ru"))

    async def test_message_filtering_in_waiting_location(self):
        """
        LO7 -> LO9: Lokatsiya bosqichida boshqa xabar (matn, rasm) yuborilsa rad etiladi.
        """
        user_id = 777777777
        await create_user(user_id, "Shahzod", "Bekov", "+998909990011", "en")

        msg = MagicMock()
        msg.from_user.id = user_id
        msg.text = "Here is my location"
        msg.location = None
        msg.answer = AsyncMock()

        state = FakeFSMContext(
            initial_state=LocationStates.waiting_location,
            initial_data={
                "language": "en",
                "address_text": "123 Main St"
            }
        )

        await process_location_invalid(msg, state)

        # Holat waiting_location da qolishi kerak
        self.assertEqual(await state.get_state(), LocationStates.waiting_location)
        msg.answer.assert_called_once()
        sent_text = msg.answer.call_args[0][0]
        self.assertIn(t("location_only", "en"), sent_text)

    async def test_cancel_location_process(self):
        """Bekor qilish tugmasi yoki /cancel bosilganda state tozalanadi."""
        user_id = 888888888
        await create_user(user_id, "Temur", "Rustamov", "+998901239876", "ru")

        msg = MagicMock()
        msg.from_user.id = user_id
        msg.text = "❌ Отмена"
        msg.answer = AsyncMock()

        state = FakeFSMContext(
            initial_state=LocationStates.waiting_address_text,
            initial_data={"language": "ru"}
        )

        await cancel_location_process(msg, state)

        self.assertIsNone(await state.get_state())
        msg.answer.assert_called_once()
        sent_text = msg.answer.call_args[0][0]
        self.assertIn(t("cancelled", "ru"), sent_text)
        kb = msg.answer.call_args[1]["reply_markup"]
        self.assertEqual(kb.keyboard[0][0].text, t("menu_products", "ru"))


if __name__ == "__main__":
    unittest.main()
