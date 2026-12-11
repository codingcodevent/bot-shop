import asyncio
import os
import unittest
from unittest.mock import AsyncMock, MagicMock

# Environment setup
os.environ["BOT_TOKEN"] = "123456789:TEST_BOT_TOKEN_FOR_UNITTESTS"

from database.db import init_db, DB_PATH
from database.models import get_user, create_user
from keyboards.inline_kb import get_language_keyboard
from keyboards.reply_kb import get_contact_keyboard, get_main_keyboard
from utils.filters import IsValidName
from utils.i18n import t
from handlers.states import Registration
from handlers.start import cmd_start
from handlers.registration import (
    process_language_choice,
    process_first_name,
    process_first_name_invalid,
    process_last_name,
    process_last_name_invalid,
    process_contact,
    process_contact_invalid,
    process_cancel,
)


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


class TestStage2Registration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        # Clean DB for testing
        if os.path.exists(DB_PATH):
            try:
                os.remove(DB_PATH)
            except Exception:
                pass
        await init_db()

    async def test_keyboards(self):
        """Test inline and reply keyboard structures."""
        # 1. Language keyboard
        lang_kb = get_language_keyboard()
        buttons = lang_kb.inline_keyboard[0]
        self.assertEqual(len(buttons), 2)
        self.assertIn(buttons[0].callback_data, ("lang_ru", "lang:ru"))
        self.assertIn(buttons[1].callback_data, ("lang_en", "lang:en"))

        # 2. Contact keyboard
        contact_kb_ru = get_contact_keyboard("ru")
        self.assertTrue(contact_kb_ru.keyboard[0][0].request_contact)
        self.assertEqual(contact_kb_ru.keyboard[0][0].text, t("share_contact_btn", "ru"))

        contact_kb_en = get_contact_keyboard("en")
        self.assertTrue(contact_kb_en.keyboard[0][0].request_contact)
        self.assertEqual(contact_kb_en.keyboard[0][0].text, t("share_contact_btn", "en"))

        # 3. Main menu keyboard (2x2 layout)
        main_kb_ru = get_main_keyboard("ru")
        self.assertEqual(len(main_kb_ru.keyboard), 2)
        self.assertEqual(len(main_kb_ru.keyboard[0]), 2)
        self.assertEqual(len(main_kb_ru.keyboard[1]), 2)
        self.assertEqual(main_kb_ru.keyboard[0][0].text, t("menu_products", "ru"))
        self.assertEqual(main_kb_ru.keyboard[0][1].text, t("menu_profile", "ru"))
        self.assertEqual(main_kb_ru.keyboard[1][0].text, t("menu_orders", "ru"))
        self.assertEqual(main_kb_ru.keyboard[1][1].text, t("menu_location", "ru"))

    async def test_is_valid_name_filter(self):
        """Test IsValidName filter with various valid and invalid names."""
        filter_obj = IsValidName()

        async def check(text):
            msg = MagicMock()
            msg.text = text
            return await filter_obj(msg)

        # Valid names
        self.assertTrue(await check("Alisher"))
        self.assertTrue(await check("Алишер"))
        self.assertTrue(await check("Анна-Мария"))
        self.assertTrue(await check("O'tkir"))
        self.assertTrue(await check("John"))

        # Invalid names
        self.assertFalse(await check("A"))            # 1 char (too short)
        self.assertFalse(await check(""))             # empty
        self.assertFalse(await check(None))           # None
        self.assertFalse(await check("Alisher123"))   # numbers
        self.assertFalse(await check("John 😀"))       # emoji
        self.assertFalse(await check("A" * 55))       # > 50 chars

    async def test_start_unregistered_user(self):
        """Unregistered user /start should present language selection."""
        message = MagicMock()
        message.from_user = MagicMock(id=999001, first_name="Jasur")
        message.answer = AsyncMock()
        state = FakeFSMContext()

        await cmd_start(message, state)

        message.answer.assert_called_once()
        args, kwargs = message.answer.call_args
        self.assertIn("Выберите язык", args[0])
        self.assertIsNotNone(kwargs.get("reply_markup"))

    async def test_start_registered_user(self):
        """Registered user /start should welcome them back with main menu."""
        await create_user(999002, "Jasur", "Karimov", "+998901234567", "en")

        message = MagicMock()
        message.from_user = MagicMock(id=999002, first_name="Jasur")
        message.answer = AsyncMock()
        state = FakeFSMContext()

        await cmd_start(message, state)

        message.answer.assert_called_once()
        args, kwargs = message.answer.call_args
        self.assertIn("Welcome back, Jasur", args[0])
        self.assertIsNotNone(kwargs.get("reply_markup"))

    async def test_full_registration_flow(self):
        """End-to-end registration flow test: Lang -> Name -> Last Name -> Contact."""
        tg_id = 999100
        state = FakeFSMContext()

        # Step 0: Language selection callback
        cb = MagicMock()
        cb.from_user = MagicMock(id=tg_id)
        cb.data = "lang_ru"
        cb.answer = AsyncMock()
        cb.message = MagicMock()
        cb.message.edit_text = AsyncMock()
        cb.message.answer = AsyncMock()

        await process_language_choice(cb, state)

        self.assertEqual(await state.get_state(), Registration.waiting_first_name)
        data = await state.get_data()
        self.assertEqual(data.get("language"), "ru")
        cb.message.edit_text.assert_called_once_with(t("language_set", "ru"))
        cb.message.answer.assert_called_once_with(t("enter_first_name", "ru"))

        # Step 1: First name validation failure
        msg_inv_first = MagicMock()
        msg_inv_first.from_user = MagicMock(id=tg_id)
        msg_inv_first.text = "Alisher123"
        msg_inv_first.answer = AsyncMock()

        await process_first_name_invalid(msg_inv_first, state)
        msg_inv_first.answer.assert_called_once_with(t("invalid_name", "ru"))

        # Step 1: First name success
        msg_first = MagicMock()
        msg_first.from_user = MagicMock(id=tg_id)
        msg_first.text = "Алишер"
        msg_first.answer = AsyncMock()

        await process_first_name(msg_first, state)

        self.assertEqual(await state.get_state(), Registration.waiting_last_name)
        data = await state.get_data()
        self.assertEqual(data.get("first_name"), "Алишер")
        msg_first.answer.assert_called_once_with(t("enter_last_name", "ru"))

        # Step 2: Last name validation failure
        msg_inv_last = MagicMock()
        msg_inv_last.from_user = MagicMock(id=tg_id)
        msg_inv_last.text = "K"
        msg_inv_last.answer = AsyncMock()

        await process_last_name_invalid(msg_inv_last, state)
        msg_inv_last.answer.assert_called_once_with(t("invalid_last_name", "ru"))

        # Step 2: Last name success
        msg_last = MagicMock()
        msg_last.from_user = MagicMock(id=tg_id)
        msg_last.text = "Каримов"
        msg_last.answer = AsyncMock()

        await process_last_name(msg_last, state)

        self.assertEqual(await state.get_state(), Registration.waiting_contact)
        data = await state.get_data()
        self.assertEqual(data.get("last_name"), "Каримов")
        msg_last.answer.assert_called_once()
        args, kwargs = msg_last.answer.call_args
        self.assertEqual(args[0], t("share_contact", "ru"))
        self.assertIsNotNone(kwargs.get("reply_markup"))

        # Step 3: Contact invalid (user sends text instead of button)
        msg_inv_contact = MagicMock()
        msg_inv_contact.from_user = MagicMock(id=tg_id)
        msg_inv_contact.text = "+998901234567"
        msg_inv_contact.answer = AsyncMock()

        await process_contact_invalid(msg_inv_contact, state)
        msg_inv_contact.answer.assert_called_once()
        args, kwargs = msg_inv_contact.answer.call_args
        self.assertEqual(args[0], t("contact_only", "ru"))

        # Step 3: Other person's contact shared
        msg_other_contact = MagicMock()
        msg_other_contact.from_user = MagicMock(id=tg_id)
        msg_other_contact.contact = MagicMock(
            user_id=888888,  # Different user
            phone_number="998901234567"
        )
        msg_other_contact.answer = AsyncMock()

        await process_contact(msg_other_contact, state)
        msg_other_contact.answer.assert_called_once()
        args, _ = msg_other_contact.answer.call_args
        self.assertEqual(args[0], t("contact_only", "ru"))

        # Step 3: User shares their own contact
        msg_contact = MagicMock()
        msg_contact.from_user = MagicMock(id=tg_id, first_name="Алишер", last_name="Каримов")
        msg_contact.contact = MagicMock(
            user_id=tg_id,
            phone_number="998901234567"
        )
        msg_contact.answer = AsyncMock()

        await process_contact(msg_contact, state)

        # FSM should be cleared
        self.assertIsNone(await state.get_state())

        # Registration complete message with main menu keyboard
        msg_contact.answer.assert_called_once()
        args, kwargs = msg_contact.answer.call_args
        self.assertIn("Регистрация завершена", args[0])
        self.assertIn("Алишер", args[0])
        self.assertIsNotNone(kwargs.get("reply_markup"))

        # Verify record in SQLite database
        user = await get_user(tg_id)
        self.assertIsNotNone(user)
        self.assertEqual(user["telegram_id"], tg_id)
        self.assertEqual(user["first_name"], "Алишер")
        self.assertEqual(user["last_name"], "Каримов")
        self.assertEqual(user["phone"], "+998901234567")
        self.assertEqual(user["language"], "ru")

    async def test_cancel_command(self):
        """Test /cancel command resets state."""
        state = FakeFSMContext(
            initial_state=Registration.waiting_first_name,
            initial_data={"language": "ru"}
        )
        msg = MagicMock()
        msg.answer = AsyncMock()

        await process_cancel(msg, state)

        self.assertIsNone(await state.get_state())
        msg.answer.assert_called_once_with(t("cancelled", "ru"))


if __name__ == "__main__":
    unittest.main()
