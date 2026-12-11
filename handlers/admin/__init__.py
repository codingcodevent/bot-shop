from aiogram import Router

from handlers.admin.admin_menu import router as admin_menu_router
from handlers.admin.category_mgmt import router as category_mgmt_router
from handlers.admin.product_mgmt import router as product_mgmt_router
from handlers.admin.order_mgmt import router as order_mgmt_router
from handlers.admin.stats import router as stats_router

router = Router(name="admin_root")

router.include_router(admin_menu_router)
router.include_router(category_mgmt_router)
router.include_router(product_mgmt_router)
router.include_router(order_mgmt_router)
router.include_router(stats_router)

__all__ = ["router"]
