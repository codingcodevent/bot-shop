import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from aiogram.fsm.context import FSMContext

from database.models import (
    get_stats,
    get_weekly_orders,
    get_weekly_users,
    get_monthly_users,
    get_monthly_revenue,
    get_today_hourly_orders,
    get_category_sales,
)
from keyboards.admin_kb import get_charts_inline_keyboard
from utils.charts import (
    create_weekly_orders_chart,
    create_weekly_users_chart,
    create_category_pie_chart,
    create_monthly_revenue_chart,
    create_hourly_orders_chart,
    create_combined_overview_chart,
)
from utils.filters import IsAdmin

logger = logging.getLogger(__name__)
router = Router(name="stats")


@router.message(IsAdmin(), F.text == "📊 Statistika")
async def show_admin_stats(message: Message, state: FSMContext):
    """Admin umumiy statistikasi va asosiy diagrammalar."""
    await state.clear()
    await message.answer("⏳ Statistika tayyorlanmoqda...")

    stats = await get_stats()

    stats_text = (
        "📊 <b>Bot Statistikasi</b>\n"
        "━━━━━━━━━━━━━━━━━\n\n"
        f"👤 Jami foydalanuvchilar: <b>{stats.get('total_users', 0):,}</b>\n"
        f"🆕 Bugun qo'shilganlar: <b>{stats.get('today_users', 0):,}</b>\n"
        f"📈 Oxirgi 7 kunda qo'shilganlar: <b>{stats.get('weekly_users', 0):,}</b>\n"
        f"📁 Faol kategoriyalar: <b>{stats.get('total_categories', 0):,}</b>\n"
        f"🛍 Faol mahsulotlar: <b>{stats.get('total_products', 0):,}</b>\n"
        f"📦 Jami buyurtmalar: <b>{stats.get('total_orders', 0):,}</b>\n"
        f"✅ To'langan buyurtmalar: <b>{stats.get('paid_orders', 0):,}</b>\n"
        f"⭐ Jami tushum (Telegram Stars): <b>{stats.get('total_revenue_stars', 0):,} Stars</b>\n\n"
        f"🗓 Hisobot vaqti: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n"
        "👇 Boshqa diagrammalarni ko'rish uchun tugmalardan tanlang:"
    )
    await message.answer(
        stats_text,
        reply_markup=get_charts_inline_keyboard(),
        parse_mode="HTML"
    )

    # 1. Haftalik yangi foydalanuvchilar diagrammasi
    try:
        weekly_users = await get_weekly_users()
        if any(weekly_users.values()):
            users_chart = await create_weekly_users_chart(weekly_users, days=7)
            await message.answer_photo(
                BufferedInputFile(users_chart.read(), filename="weekly_users.png"),
                caption=(
                    f"👥 Oxirgi 7 kunlik yangi foydalanuvchilar "
                    f"(Jami: {sum(weekly_users.values())} ta)"
                )
            )
    except Exception:
        logger.exception("Haftalik foydalanuvchilar diagrammasini yaratishda xatolik")

    # 2. Haftalik buyurtmalar chiziqli grafigi
    try:
        weekly_data = await get_weekly_orders()
        if any(weekly_data.values()):
            weekly_chart = await create_weekly_orders_chart(weekly_data)
            await message.answer_photo(
                BufferedInputFile(weekly_chart.read(), filename="weekly_orders.png"),
                caption="📈 Oxirgi 7 kunlik buyurtmalar dinamikasi"
            )
    except Exception:
        logger.exception("Haftalik buyurtmalar diagrammasini yaratishda xatolik")

    # 3. Kategoriyalar bo'yicha sotuvlar diagrammasi
    try:
        category_data = await get_category_sales()
        if category_data and any(category_data.values()):
            pie_chart = await create_category_pie_chart(category_data)
            await message.answer_photo(
                BufferedInputFile(pie_chart.read(), filename="category_sales.png"),
                caption="🥧 Kategoriya bo'yicha sotuvlar taqsimoti"
            )
    except Exception:
        logger.exception("Kategoriya sotuvlari diagrammasini yaratishda xatolik")


@router.message(IsAdmin(), F.text == "📈 Diagrammalar")
@router.message(Command("charts", "diagramma"), IsAdmin())
async def show_charts_menu(message: Message, state: FSMContext):
    """Diagrammalar bo'limi menyusini ochish."""
    await state.clear()
    await message.answer(
        "📈 <b>Diagrammalar va Analitika</b>\n"
        "━━━━━━━━━━━━━━━━━\n\n"
        "Ko'rmoqchi bo'lgan diagramma turini tanlang:",
        reply_markup=get_charts_inline_keyboard(),
        parse_mode="HTML"
    )


@router.callback_query(IsAdmin(), F.data.startswith("adm_chart:"))
async def handle_chart_callback(callback: CallbackQuery):
    """Tanlangan diagrammani yaratish va adminga yuborish."""
    chart_type = callback.data.split(":", 1)[1]
    await callback.answer("⏳ Diagramma tayyorlanmoqda...")

    try:
        if chart_type == "users_7d":
            data = await get_weekly_users(days=7)
            total_new = sum(data.values())
            chart_buf = await create_weekly_users_chart(data, days=7)
            await callback.message.answer_photo(
                BufferedInputFile(chart_buf.read(), filename="users_7d.png"),
                caption=(
                    f"👥 <b>Oxirgi 7 kunlik yangi foydalanuvchilar</b>\n"
                    f"Jami qo'shilganlar: <b>{total_new:,} ta</b>"
                ),
                parse_mode="HTML"
            )

        elif chart_type == "users_30d":
            data = await get_monthly_users()
            total_new = sum(data.values())
            chart_buf = await create_weekly_users_chart(data, days=30)
            await callback.message.answer_photo(
                BufferedInputFile(chart_buf.read(), filename="users_30d.png"),
                caption=(
                    f"📅 <b>Oxirgi 30 kunlik yangi foydalanuvchilar</b>\n"
                    f"Jami qo'shilganlar: <b>{total_new:,} ta</b>"
                ),
                parse_mode="HTML"
            )

        elif chart_type == "orders_7d":
            data = await get_weekly_orders()
            total_orders = sum(data.values())
            chart_buf = await create_weekly_orders_chart(data)
            await callback.message.answer_photo(
                BufferedInputFile(chart_buf.read(), filename="orders_7d.png"),
                caption=(
                    f"📈 <b>Oxirgi 7 kunlik buyurtmalar dinamikasi</b>\n"
                    f"Jami buyurtmalar: <b>{total_orders:,} ta</b>"
                ),
                parse_mode="HTML"
            )

        elif chart_type == "hourly_orders":
            data = await get_today_hourly_orders()
            total_today = sum(data.values())
            chart_buf = await create_hourly_orders_chart(data)
            await callback.message.answer_photo(
                BufferedInputFile(chart_buf.read(), filename="hourly_orders.png"),
                caption=(
                    f"🕐 <b>Bugungi buyurtmalar (soatlar bo'yicha)</b>\n"
                    f"Bugungi jami: <b>{total_today:,} ta</b>"
                ),
                parse_mode="HTML"
            )

        elif chart_type == "monthly_revenue":
            data = await get_monthly_revenue()
            total_stars = sum(data.values())
            chart_buf = await create_monthly_revenue_chart(data)
            await callback.message.answer_photo(
                BufferedInputFile(chart_buf.read(), filename="monthly_revenue.png"),
                caption=(
                    f"⭐ <b>Oxirgi 30 kunlik daromad</b>\n"
                    f"Jami tushum: <b>{total_stars:,} Stars</b>"
                ),
                parse_mode="HTML"
            )

        elif chart_type == "categories":
            data = await get_category_sales()
            chart_buf = await create_category_pie_chart(data)
            await callback.message.answer_photo(
                BufferedInputFile(chart_buf.read(), filename="category_sales.png"),
                caption="🥧 <b>Kategoriya bo'yicha sotuvlar taqsimoti</b>",
                parse_mode="HTML"
            )

        elif chart_type == "overview":
            users_data = await get_weekly_users(days=7)
            orders_data = await get_weekly_orders()
            category_data = await get_category_sales()
            chart_buf = await create_combined_overview_chart(
                orders_data=orders_data,
                users_data=users_data,
                category_data=category_data
            )
            await callback.message.answer_photo(
                BufferedInputFile(chart_buf.read(), filename="overview_dashboard.png"),
                caption=(
                    "📊 <b>Umumiy analitik diagramma (7 kun)</b>\n"
                    f"👥 Yangi foydalanuvchilar: <b>{sum(users_data.values()):,} ta</b>\n"
                    f"📦 Buyurtmalar: <b>{sum(orders_data.values()):,} ta</b>"
                ),
                parse_mode="HTML"
            )

        else:
            await callback.message.answer("❌ Noma'lum diagramma turi.")

    except Exception:
        logger.exception("Diagramma yaratishda xatolik (type=%s)", chart_type)
        await callback.message.answer(
            "❌ Diagrammani yaratishda xatolik yuz berdi. Keyinroq qayta urinib ko'ring."
        )
