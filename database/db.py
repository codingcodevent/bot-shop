import os
import logging
import aiosqlite
from config import ADMIN_IDS

logger = logging.getLogger(__name__)

# Baza yo'li: data/shop.db (PLAN.md bo'yicha)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "shop.db")


async def get_db() -> aiosqlite.Connection:
    """
    Asinxron SQLite ma'lumotlar bazasiga ulanish.
    Row factory ni sozlaydi va Foreign Key cheklovlarini yoqadi.
    """
    os.makedirs(DATA_DIR, exist_ok=True)
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    await db.execute("PRAGMA foreign_keys = ON;")
    return db


async def init_db() -> None:
    """
    PLAN.md bo'yicha barcha jadvallarni va indekslarni yaratish.
    Jadvallar:
      1. USERS (id, telegram_id, first_name, last_name, phone, language, address_text, latitude, longitude, created_at, updated_at)
      2. CATEGORIES (id, name_uz, name_ru, name_en, is_active, sort_order, created_at)
      3. PRODUCTS (id, category_id, name_ru, name_en, description_ru, description_en, price_stars, photo_file_id, is_active, created_at)
      4. ORDERS (id, user_id, product_id, quantity, total_stars, status, telegram_payment_id, created_at)
      5. ADMINS (id, telegram_id, role, created_at)
    """
    os.makedirs(DATA_DIR, exist_ok=True)

    async with aiosqlite.connect(DB_PATH) as db:
        # WAL rejimi va Foreign Key cheklovlarini yoqish
        await db.execute("PRAGMA journal_mode = WAL;")
        await db.execute("PRAGMA foreign_keys = ON;")

        # 1. USERS jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                first_name TEXT,
                last_name TEXT,
                phone TEXT,
                language TEXT DEFAULT 'ru' CHECK(language IN ('ru', 'en')),
                address_text TEXT,
                latitude REAL,
                longitude REAL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 2. CATEGORIES jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name_uz TEXT,
                name_ru TEXT NOT NULL,
                name_en TEXT NOT NULL,
                is_active INTEGER DEFAULT 1,
                sort_order INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 3. PRODUCTS jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                name_ru TEXT NOT NULL,
                name_en TEXT NOT NULL,
                description_ru TEXT,
                description_en TEXT,
                price_stars INTEGER NOT NULL,
                photo_file_id TEXT,
                is_active INTEGER DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE CASCADE
            )
        """)

        # 4. ORDERS jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER DEFAULT 1,
                total_stars INTEGER NOT NULL,
                status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'paid', 'delivered', 'cancelled')),
                telegram_payment_id TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE RESTRICT
            )
        """)

        # 5. ADMINS jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                role TEXT DEFAULT 'admin' CHECK(role IN ('superadmin', 'admin')),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Trigger: Users jadvali yangilanganda updated_at maydonini avtomatik yangilash
        await db.execute("""
            CREATE TRIGGER IF NOT EXISTS trg_users_updated_at
            AFTER UPDATE ON users
            FOR EACH ROW
            BEGIN
                UPDATE users SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
            END;
        """)

        # Tezkor qidiruv uchun indekslar
        await db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_telegram_id ON users (telegram_id);")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_users_created_at ON users (created_at);")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_categories_active_sort ON categories (is_active, sort_order);")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products (category_id, is_active);")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_orders_user ON orders (user_id);")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_orders_product ON orders (product_id);")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_orders_status ON orders (status);")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders (created_at);")
        await db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_admins_telegram_id ON admins (telegram_id);")

        # config.py dagi ADMIN_IDS ni admins jadvaliga superadmin sifatida kiritish
        for admin_id in ADMIN_IDS:
            await db.execute(
                "INSERT OR IGNORE INTO admins (telegram_id, role) VALUES (?, 'superadmin')",
                (admin_id,)
            )

        await db.commit()
        logger.info(f"Database tayyorlandi: {DB_PATH}")


# Eski handlerlar bilan moslik uchun backward compatibility importlar
from database.models import (  # noqa: E402
    add_category, get_all_categories, get_category_by_id,
    add_product, get_products_by_category, get_total_products,
    get_total_users, get_total_orders, get_total_revenue, get_total_stars,
    get_today_orders, get_today_orders_count, get_today_total_sum,
    get_today_stars, get_today_hourly_orders,
    get_today_users_count, get_weekly_users, get_monthly_users,
    get_weekly_orders, get_monthly_revenue, get_category_sales,
    get_top_category
)

