from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database.models import get_all_orders, update_order_status, get_order
from utils.filters import IsAdmin

router = Router(name="order_mgmt")


@router.message(IsAdmin(), F.text == "📋 Buyurtmalar")
async def show_orders_mgmt(message: Message, state: FSMContext):
    """Admin buyurtmalar ro'yxati."""
    await state.clear()
    orders = await get_all_orders(limit=10)

    if not orders:
        await message.answer("📭 Hozircha buyurtmalar mavjud emas.")
        return

    await message.answer("📋 <b>Oxirgi 10 ta buyurtma:</b>", parse_mode="HTML")

    status_icons = {
        "pending": "⏳ Kutilmoqda",
        "paid": "✅ To'langan",
        "delivered": "📬 Yetkazilgan",
        "cancelled": "❌ Bekor qilingan"
    }

    for o in orders:
        status_text = status_icons.get(o['status'], o['status'])
        user_name = f"{o.get('first_name', '')} {o.get('last_name', '')}".strip() or "Noma'lum"
        phone = o.get("phone", "—")
        prod_name = o.get("product_name_ru") or o.get("product_name_en") or "Mahsulot"

        text = (
            f"📦 <b>Buyurtma #{o['id']}</b>\n"
            f"👤 Mijoz: <b>{user_name}</b> ({phone})\n"
            f"🛍 Mahsulot: <b>{prod_name}</b>\n"
            f"💰 Narxi: ⭐ <b>{o.get('total_stars', 0)} Stars</b>\n"
            f"📅 Sana: {str(o.get('created_at', ''))[:16]}\n"
            f"📊 Holati: <b>{status_text}</b>"
        )

        buttons = [
            [
                InlineKeyboardButton(text="📬 Yetkazildi", callback_data=f"adm_status:{o['id']}:delivered"),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"adm_status:{o['id']}:cancelled"),
            ]
        ]
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(IsAdmin(), F.data.startswith("adm_status:"))
async def cb_change_order_status(callback: CallbackQuery):
    """Buyurtma holatini o'zgartirish."""
    parts = callback.data.split(":")
    order_id = int(parts[1])
    new_status = parts[2]

    await update_order_status(order_id, new_status)
    await callback.answer(f"Buyurtma #{order_id} holati yangilandi!")

    # Xabardagi holat matnini yangilash
    order = await get_order(order_id)
    if order:
        status_icons = {
            "pending": "⏳ Kutilmoqda",
            "paid": "✅ To'langan",
            "delivered": "📬 Yetkazilgan",
            "cancelled": "❌ Bekor qilingan"
        }
        status_text = status_icons.get(new_status, new_status)
        user_name = f"{order.get('first_name', '')} {order.get('last_name', '')}".strip() or "Noma'lum"
        phone = order.get("phone", "—")
        prod_name = order.get("product_name_ru") or order.get("product_name_en") or "Mahsulot"

        text = (
            f"📦 <b>Buyurtma #{order['id']}</b>\n"
            f"👤 Mijoz: <b>{user_name}</b> ({phone})\n"
            f"🛍 Mahsulot: <b>{prod_name}</b>\n"
            f"💰 Narxi: ⭐ <b>{order.get('total_stars', 0)} Stars</b>\n"
            f"📅 Sana: {str(order.get('created_at', ''))[:16]}\n"
            f"📊 Holati: <b>{status_text}</b>"
        )
        try:
            await callback.message.edit_text(text, parse_mode="HTML")
        except Exception:
            pass
