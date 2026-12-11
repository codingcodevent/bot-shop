from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, PreCheckoutQuery, LabeledPrice

from database.models import get_user, get_product, create_order
from utils.i18n import t

router = Router(name="payment")


@router.callback_query(F.data.startswith("buy_stars:"))
async def handle_buy_stars(callback: CallbackQuery):
    """
    'Sotib olish' bosilganda Telegram Stars invoice (hisob-faktura) yuborish.
    Stars uchun:
      - currency = 'XTR'
      - provider_token = '' (Telegram Stars uchun bo'sh qoldiriladi)
    """
    product_id = int(callback.data.split(":")[1])
    user = await get_user(callback.from_user.id)
    lang = user.get("language", "ru") if user else "ru"

    product = await get_product(product_id)
    if not product or not product.get("is_active"):
        await callback.answer(t("order_not_available", lang), show_alert=True)
        return

    name = product.get(f"name_{lang}") or product.get("name_ru") or product.get("name_en") or "Product"
    desc = product.get(f"description_{lang}") or product.get("description_ru") or product.get("description_en") or ""
    price_stars = int(product.get("price_stars", 1))

    title = t("payment_title", lang, name=name)
    description = desc[:250] if desc else t("payment_description", lang)
    payload = f"order_{callback.from_user.id}_{product_id}"

    # Telegram Stars uchun LabeledPrice (1 star = 1 XTR)
    prices = [LabeledPrice(label=name, amount=price_stars)]

    try:
        await callback.message.bot.send_invoice(
            chat_id=callback.from_user.id,
            title=title,
            description=description,
            payload=payload,
            currency="XTR",
            prices=prices,
            provider_token="",  # Telegram Stars uchun bo'sh string
        )
        await callback.answer()
    except Exception as e:
        await callback.answer(f"Xatolik: {e}", show_alert=True)


@router.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    """
    Telegram to'lov oynasini tasdiqlash (Pre-checkout tekshiruvi).
    Stars yetarliligi va buyurtma holatini Telegram o'zi tekshiradi.
    """
    await pre_checkout_query.answer(ok=True)


@router.message(F.successful_payment)
async def process_successful_payment(message: Message):
    """
    Telegram Stars to'lovi muvaffaqiyatli yakunlanganda:
    Buyurtmani DB ga saqlash va foydalanuvchiga tasdiq xabarini yuborish.
    """
    payment = message.successful_payment
    payload = payment.invoice_payload  # Masalan: order_123456_5
    telegram_payment_id = payment.telegram_payment_charge_id
    total_stars = payment.total_amount

    user = await get_user(message.from_user.id)
    lang = user.get("language", "ru") if user else "ru"
    user_db_id = user["id"] if user else message.from_user.id

    # Product ID ni payload dan ajratib olish
    product_id = 0
    try:
        parts = payload.split("_")
        product_id = int(parts[2])
    except Exception:
        pass

    # Buyurtmani bazaga yozish
    order_id = await create_order(
        user_id=user_db_id,
        product_id=product_id,
        total_stars=total_stars,
        telegram_payment_id=telegram_payment_id
    )

    await message.answer(
        t("payment_success", lang, order_id=order_id),
        parse_mode="HTML"
    )
