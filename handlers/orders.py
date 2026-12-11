from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from database.models import get_user, get_user_orders
from utils.i18n import t

router = Router(name="orders")


@router.message(F.text.in_({"📦 Заказы", "📦 Orders"}))
async def handle_orders_menu(message: Message, state: FSMContext):
    """Foydalanuvchining buyurtmalarini chiqarish."""
    await state.clear()
    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"

    orders = await get_user_orders(message.from_user.id)
    if not orders:
        await message.answer(t("no_orders", lang))
        return

    await message.answer(t("orders_title", lang), parse_mode="HTML")

    status_keys = {
        "pending": "status_pending",
        "paid": "status_paid",
        "delivered": "status_delivered",
        "cancelled": "status_cancelled"
    }

    # Oxirgi 10 ta buyurtmani ko'rsatish
    for order in orders[:10]:
        status_raw = order.get("status", "pending")
        status_label = t(status_keys.get(status_raw, "status_pending"), lang)

        product_name = (
            order.get(f"product_name_{lang}")
            or order.get("product_name_ru")
            or order.get("product_name_en")
            or "Product"
        )
        price = order.get("total_stars") or order.get("product_price_stars") or 0
        date = str(order.get("created_at", ""))[:16]

        card = t(
            "order_card",
            lang,
            order_id=order["id"],
            product_name=product_name,
            price=price,
            date=date,
            status=status_label
        )
        await message.answer(card, parse_mode="HTML")
