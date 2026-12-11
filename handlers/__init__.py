from aiogram import Router

from handlers.start import router as start_router
from handlers.registration import router as registration_router
from handlers.main_menu import router as main_menu_router
from handlers.products import router as products_router
from handlers.profile import router as profile_router
from handlers.orders import router as orders_router
from handlers.location import router as location_router
from handlers.payment import router as payment_router
from handlers.admin import router as admin_router


def setup_routers() -> Router:
    """Barcha routerlarni tartib bilan bitta asosiy routerga birlashtirish."""
    root_router = Router(name="root")

    # 1. Admin routerlari (admin buyruqlari ustuvor bo'lishi uchun)
    root_router.include_router(admin_router)

    # 2. To'lov routeri (Pre-checkout va successful payment)
    root_router.include_router(payment_router)

    # 3. Start va Ro'yxatdan o'tish
    root_router.include_router(start_router)
    root_router.include_router(registration_router)

    # 4. Foydalanuvchi asosiy bo'limlari
    root_router.include_router(main_menu_router)
    root_router.include_router(products_router)
    root_router.include_router(profile_router)
    root_router.include_router(orders_router)
    root_router.include_router(location_router)

    return root_router


__all__ = [
    "setup_routers",
    "start_router",
    "registration_router",
    "main_menu_router",
    "products_router",
    "profile_router",
    "orders_router",
    "location_router",
    "payment_router",
    "admin_router",
]
