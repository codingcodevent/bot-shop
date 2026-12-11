import os
import tempfile
import unittest
import warnings
from unittest.mock import AsyncMock, MagicMock, patch

os.environ.setdefault("BOT_TOKEN", "123456789:TEST_BOT_TOKEN_FOR_UNITTESTS")

import database.db as db_module
from database.db import init_db
from database.models import (
    create_user,
    create_category,
    create_product,
    create_order,
    get_stats,
    get_today_users_count,
    get_weekly_users,
    get_monthly_users,
    get_weekly_orders,
    get_category_sales,
)
from keyboards.admin_kb import get_admin_keyboard, get_charts_inline_keyboard
from utils.charts import (
    create_weekly_users_chart,
    create_weekly_orders_chart,
    create_category_pie_chart,
    create_monthly_revenue_chart,
    create_hourly_orders_chart,
    create_combined_overview_chart,
)
from handlers.admin.stats import (
    show_admin_stats,
    show_charts_menu,
    handle_chart_callback,
)

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class TestChartsAndUserAnalytics(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.temp_db_path = os.path.join(self.tmpdir.name, "test_shop.db")
        self.db_patch = patch.object(db_module, "DB_PATH", self.temp_db_path)
        self.data_dir_patch = patch.object(db_module, "DATA_DIR", self.tmpdir.name)
        self.db_patch.start()
        self.data_dir_patch.start()
        await init_db()

        # Seed sample users, category, product, and order
        await create_user(10001, "Ali", "Valiyev", "+998901112233", "ru")
        await create_user(10002, "Malika", "Karimova", "+998901112244", "en")
        cat_id = await create_category("Kitoblar", "Books", "Kitoblar")
        prod_id = await create_product(cat_id, "Python", "Python", "Desc", "Desc", 50)
        user_db = await db_module.get_db()
        try:
            cursor = await user_db.execute("SELECT id FROM users WHERE telegram_id = 10001")
            user_pk = (await cursor.fetchone())[0]
        finally:
            await user_db.close()
        await create_order(user_pk, prod_id, 1, 50, "paid")

    async def asyncTearDown(self):
        self.db_patch.stop()
        self.data_dir_patch.stop()
        self.tmpdir.cleanup()

    async def test_user_analytics_queries(self):
        today_count = await get_today_users_count()
        self.assertEqual(today_count, 2)

        weekly = await get_weekly_users(days=7)
        self.assertEqual(len(weekly), 7)
        self.assertEqual(sum(weekly.values()), 2)

        monthly = await get_monthly_users()
        self.assertEqual(len(monthly), 30)
        self.assertEqual(sum(monthly.values()), 2)

        stats = await get_stats()
        self.assertEqual(stats["total_users"], 2)
        self.assertEqual(stats["today_users"], 2)
        self.assertEqual(stats["weekly_users"], 2)

    async def test_chart_generators_produce_valid_png_without_warnings(self):
        weekly_users = await get_weekly_users(days=7)
        monthly_users = await get_monthly_users()
        weekly_orders = await get_weekly_orders()
        category_sales = await get_category_sales()

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            buffers = [
                await create_weekly_users_chart(weekly_users, days=7),
                await create_weekly_users_chart(monthly_users, days=30),
                await create_weekly_users_chart({"01.11": 0, "02.11": 0}, days=2),
                await create_weekly_orders_chart(weekly_orders),
                await create_category_pie_chart(category_sales),
                await create_category_pie_chart({}),
                await create_monthly_revenue_chart({"01.11": 100, "02.11": 250}),
                await create_hourly_orders_chart({10: 2, 14: 5}),
                await create_combined_overview_chart(weekly_orders, weekly_users, category_sales),
                await create_combined_overview_chart(weekly_orders, weekly_users, {}),
            ]

        glyph_warnings = [w for w in caught if "Glyph" in str(w.message)]
        self.assertEqual(glyph_warnings, [], f"Unexpected glyph warnings: {glyph_warnings}")

        for buf in buffers:
            raw = buf.getvalue()
            self.assertTrue(raw.startswith(PNG_SIGNATURE), "Output is not a valid PNG")
            self.assertGreater(len(raw), 1000)

    async def test_admin_keyboards(self):
        admin_kb = get_admin_keyboard()
        flat_texts = [btn.text for row in admin_kb.keyboard for btn in row]
        self.assertIn("📈 Diagrammalar", flat_texts)
        self.assertIn("📊 Statistika", flat_texts)

        charts_kb = get_charts_inline_keyboard()
        callbacks = [btn.callback_data for row in charts_kb.inline_keyboard for btn in row]
        for expected in (
            "adm_chart:users_7d",
            "adm_chart:users_30d",
            "adm_chart:orders_7d",
            "adm_chart:hourly_orders",
            "adm_chart:monthly_revenue",
            "adm_chart:categories",
            "adm_chart:overview",
        ):
            self.assertIn(expected, callbacks)

    async def test_stats_and_charts_handlers(self):
        state = MagicMock()
        state.clear = AsyncMock()

        # Test show_charts_menu
        msg_menu = MagicMock()
        msg_menu.answer = AsyncMock()
        await show_charts_menu(msg_menu, state)
        msg_menu.answer.assert_awaited_once()

        # Test show_admin_stats (text + 3 photos: users, orders, categories)
        msg_stats = MagicMock()
        msg_stats.answer = AsyncMock()
        msg_stats.answer_photo = AsyncMock()
        await show_admin_stats(msg_stats, state)
        self.assertEqual(msg_stats.answer.await_count, 2)
        self.assertEqual(msg_stats.answer_photo.await_count, 3)

        # Test every adm_chart callback
        for chart_type in (
            "users_7d",
            "users_30d",
            "orders_7d",
            "hourly_orders",
            "monthly_revenue",
            "categories",
            "overview",
        ):
            cb = MagicMock()
            cb.data = f"adm_chart:{chart_type}"
            cb.answer = AsyncMock()
            cb.message = MagicMock()
            cb.message.answer_photo = AsyncMock()
            cb.message.answer = AsyncMock()

            await handle_chart_callback(cb)
            cb.answer.assert_awaited_once()
            cb.message.answer_photo.assert_awaited_once()
            cb.message.answer.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
