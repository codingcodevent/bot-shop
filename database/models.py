from datetime import datetime, timedelta
from typing import Any
from database.db import get_db


# ==================== USERS ====================

async def get_user(telegram_id: int) -> dict | None:
    """Telegram ID bo'yicha foydalanuvchini olish."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
    finally:
        await db.close()


async def create_user(telegram_id: int, first_name: str, last_name: str,
                      phone: str, language: str = "ru") -> int:
    """Yangi foydalanuvchi yaratish yoki mavjud bo'lsa yangilash."""
    db = await get_db()
    try:
        cursor = await db.execute(
            """INSERT INTO users (telegram_id, first_name, last_name, phone, language)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(telegram_id) DO UPDATE SET
                   first_name = excluded.first_name,
                   last_name = excluded.last_name,
                   phone = excluded.phone,
                   language = excluded.language,
                   updated_at = CURRENT_TIMESTAMP""",
            (telegram_id, first_name, last_name, phone, language)
        )
        await db.commit()
        return cursor.lastrowid
    finally:
        await db.close()


async def update_user_field(telegram_id: int, field: str, value: Any) -> None:
    """Foydalanuvchining alohida maydonini yangilash."""
    allowed_fields = {
        "first_name", "last_name", "phone", "language",
        "address_text", "latitude", "longitude",
    }
    if field not in allowed_fields:
        raise ValueError(f"Maydon '{field}' ruxsat etilmagan")
    db = await get_db()
    try:
        await db.execute(
            f"UPDATE users SET {field} = ?, updated_at = CURRENT_TIMESTAMP WHERE telegram_id = ?",
            (value, telegram_id)
        )
        await db.commit()
    finally:
        await db.close()


async def update_user_location(telegram_id: int, address_text: str,
                                latitude: float, longitude: float) -> None:
    """Foydalanuvchining manzil va koordinatalarini yangilash."""
    db = await get_db()
    try:
        await db.execute(
            """UPDATE users SET address_text = ?, latitude = ?, longitude = ?,
               updated_at = CURRENT_TIMESTAMP WHERE telegram_id = ?""",
            (address_text, latitude, longitude, telegram_id)
        )
        await db.commit()
    finally:
        await db.close()


async def get_all_users() -> list[dict]:
    """Barcha foydalanuvchilar ro'yxati (eng yangilari birinchi)."""
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM users ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


async def get_total_users() -> int:
    """Jami foydalanuvchilar soni."""
    db = await get_db()
    try:
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        row = await cursor.fetchone()
        return row[0] if row else 0
    finally:
        await db.close()


# ==================== CATEGORIES ====================

async def get_categories(active_only: bool = True) -> list[dict]:
    """Barcha kategoriyalarni olish (sort_order bo'yicha)."""
    db = await get_db()
    try:
        query = "SELECT * FROM categories"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY sort_order ASC, id ASC"
        cursor = await db.execute(query)
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


async def get_all_categories() -> list[dict]:
    """Barcha kategoriyalarni olish (faol va nofaol)."""
    return await get_categories(active_only=False)


async def get_category(category_id: int) -> dict | None:
    """ID bo'yicha kategoriyani olish."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT * FROM categories WHERE id = ?", (category_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
    finally:
        await db.close()


async def get_category_by_id(category_id: int) -> dict | None:
    """ID bo'yicha kategoriyani olish (alias)."""
    return await get_category(category_id)


async def create_category(name_ru: str, name_en: str, name_uz: str = None) -> int:
    """Yangi kategoriya yaratish."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT COALESCE(MAX(sort_order), 0) + 1 FROM categories"
        )
        row = await cursor.fetchone()
        next_order = row[0] if row else 1
        cursor = await db.execute(
            "INSERT INTO categories (name_uz, name_ru, name_en, sort_order) VALUES (?, ?, ?, ?)",
            (name_uz, name_ru, name_en, next_order)
        )
        await db.commit()
        return cursor.lastrowid
    finally:
        await db.close()


async def add_category(name: str, description: str = None) -> int:
    """Eski handlerlar bilan moslik uchun alias."""
    return await create_category(name_ru=name, name_en=name, name_uz=description)


async def update_category(category_id: int, name_ru: str, name_en: str, name_uz: str = None) -> None:
    """Kategoriya nomlarini yangilash."""
    db = await get_db()
    try:
        if name_uz is not None:
            await db.execute(
                "UPDATE categories SET name_uz = ?, name_ru = ?, name_en = ? WHERE id = ?",
                (name_uz, name_ru, name_en, category_id)
            )
        else:
            await db.execute(
                "UPDATE categories SET name_ru = ?, name_en = ? WHERE id = ?",
                (name_ru, name_en, category_id)
            )
        await db.commit()
    finally:
        await db.close()


async def toggle_category(category_id: int) -> bool:
    """Kategoriya faolligini o'zgartirish (on/off)."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT is_active FROM categories WHERE id = ?", (category_id,)
        )
        row = await cursor.fetchone()
        if not row:
            return False
        new_status = 0 if row[0] else 1
        await db.execute(
            "UPDATE categories SET is_active = ? WHERE id = ?",
            (new_status, category_id)
        )
        await db.commit()
        return True
    finally:
        await db.close()


async def delete_category(category_id: int) -> None:
    """Kategoriyani o'chirish."""
    db = await get_db()
    try:
        await db.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        await db.commit()
    finally:
        await db.close()


# ==================== PRODUCTS ====================

async def get_products(category_id: int, active_only: bool = True,
                       offset: int = 0, limit: int = 5) -> tuple[list[dict], int]:
    """
    Kategoriya bo'yicha mahsulotlarni sahifalash (pagination) bilan olish.
    Qaytaradi: (mahsulotlar_royxati, jami_soni)
    """
    db = await get_db()
    try:
        where = "WHERE category_id = ?"
        params: list[Any] = [category_id]
        if active_only:
            where += " AND is_active = 1"

        cursor = await db.execute(f"SELECT COUNT(*) FROM products {where}", params)
        row = await cursor.fetchone()
        total = row[0] if row else 0

        cursor = await db.execute(
            f"SELECT * FROM products {where} ORDER BY id DESC LIMIT ? OFFSET ?",
            params + [limit, offset]
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows], total
    finally:
        await db.close()


async def get_products_by_category(category_id: int, active_only: bool = False) -> list[dict]:
    """Kategoriya bo'yicha barcha mahsulotlarni olish."""
    db = await get_db()
    try:
        query = "SELECT * FROM products WHERE category_id = ?"
        params: list[Any] = [category_id]
        if active_only:
            query += " AND is_active = 1"
        query += " ORDER BY id ASC"
        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


async def get_product(product_id: int) -> dict | None:
    """ID bo'yicha mahsulotni olish."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
    finally:
        await db.close()


async def create_product(category_id: int, name_ru: str, name_en: str,
                          description_ru: str, description_en: str,
                          price_stars: int, photo_file_id: str | None = None) -> int:
    """Yangi mahsulot yaratish."""
    db = await get_db()
    try:
        cursor = await db.execute(
            """INSERT INTO products (category_id, name_ru, name_en, description_ru,
               description_en, price_stars, photo_file_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (category_id, name_ru, name_en, description_ru, description_en,
             price_stars, photo_file_id)
        )
        await db.commit()
        return cursor.lastrowid
    finally:
        await db.close()


async def add_product(category_id: int, name: str, description: str,
                      price: float, photo_id: str) -> int:
    """Eski handlerlar bilan moslik uchun alias."""
    price_stars = int(price)
    return await create_product(
        category_id=category_id,
        name_ru=name,
        name_en=name,
        description_ru=description or "",
        description_en=description or "",
        price_stars=price_stars,
        photo_file_id=photo_id
    )


async def update_product(product_id: int, **kwargs) -> None:
    """Mahsulot parametrlarini yangilash."""
    allowed = {
        "name_ru", "name_en", "description_ru", "description_en",
        "price_stars", "photo_file_id", "category_id", "is_active",
    }
    fields = {k: v for k, v in kwargs.items() if k in allowed}
    if not fields:
        return
    db = await get_db()
    try:
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [product_id]
        await db.execute(
            f"UPDATE products SET {set_clause} WHERE id = ?", values
        )
        await db.commit()
    finally:
        await db.close()


async def toggle_product(product_id: int) -> bool:
    """Mahsulot faolligini o'zgartirish (on/off)."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT is_active FROM products WHERE id = ?", (product_id,)
        )
        row = await cursor.fetchone()
        if not row:
            return False
        new_status = 0 if row[0] else 1
        await db.execute(
            "UPDATE products SET is_active = ? WHERE id = ?",
            (new_status, product_id)
        )
        await db.commit()
        return True
    finally:
        await db.close()


async def delete_product(product_id: int) -> None:
    """Mahsulotni o'chirish."""
    db = await get_db()
    try:
        await db.execute("DELETE FROM products WHERE id = ?", (product_id,))
        await db.commit()
    finally:
        await db.close()


async def get_total_products(active_only: bool = False) -> int:
    """Jami mahsulotlar soni."""
    db = await get_db()
    try:
        query = "SELECT COUNT(*) FROM products"
        if active_only:
            query += " WHERE is_active = 1"
        cursor = await db.execute(query)
        row = await cursor.fetchone()
        return row[0] if row else 0
    finally:
        await db.close()


# ==================== ORDERS ====================

async def create_order(user_id: int, product_id: int, total_stars: int,
                       quantity: int = 1, status: str = "paid",
                       telegram_payment_id: str = None) -> int:
    """Yangi buyurtma yaratish."""
    db = await get_db()
    try:
        cursor = await db.execute(
            """INSERT INTO orders (user_id, product_id, quantity, total_stars, status, telegram_payment_id)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, product_id, quantity, total_stars, status, telegram_payment_id)
        )
        await db.commit()
        return cursor.lastrowid
    finally:
        await db.close()


async def get_order(order_id: int) -> dict | None:
    """ID bo'yicha buyurtmani mahsulot va foydalanuvchi ma'lumotlari bilan olish."""
    db = await get_db()
    try:
        cursor = await db.execute(
            """SELECT o.*, p.name_ru as product_name_ru, p.name_en as product_name_en,
                      p.price_stars as product_price_stars, p.photo_file_id,
                      u.first_name, u.last_name, u.phone, u.telegram_id as user_tg_id
               FROM orders o
               JOIN products p ON o.product_id = p.id
               JOIN users u ON o.user_id = u.id
               WHERE o.id = ?""",
            (order_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
    finally:
        await db.close()


async def get_user_orders(telegram_id: int) -> list[dict]:
    """Foydalanuvchining barcha buyurtmalarini olish."""
    db = await get_db()
    try:
        cursor = await db.execute(
            """SELECT o.*, p.name_ru as product_name_ru, p.name_en as product_name_en,
                      p.price_stars as product_price_stars, p.photo_file_id
               FROM orders o
               JOIN products p ON o.product_id = p.id
               LEFT JOIN users u ON o.user_id = u.id
               WHERE u.telegram_id = ? OR o.user_id = ?
               ORDER BY o.created_at DESC""",
            (telegram_id, telegram_id)
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


async def get_all_orders(status: str = None, limit: int = 50, offset: int = 0) -> list[dict]:
    """Barcha buyurtmalarni olish (status bo'yicha ixtiyoriy filtrlash)."""
    db = await get_db()
    try:
        query = """SELECT o.*, p.name_ru as product_name_ru, p.name_en as product_name_en,
                   p.price_stars as product_price_stars,
                   u.first_name, u.last_name, u.phone, u.telegram_id as user_tg_id
                   FROM orders o
                   JOIN products p ON o.product_id = p.id
                   JOIN users u ON o.user_id = u.id"""
        params: list[Any] = []
        if status:
            query += " WHERE o.status = ?"
            params.append(status)
        query += " ORDER BY o.created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


async def update_order_status(order_id: int, status: str) -> None:
    """Buyurtma holatini yangilash (pending, paid, delivered, cancelled)."""
    allowed_statuses = {"pending", "paid", "delivered", "cancelled"}
    if status not in allowed_statuses:
        raise ValueError(f"Noto'g'ri status: '{status}'")
    db = await get_db()
    try:
        await db.execute(
            "UPDATE orders SET status = ? WHERE id = ?", (status, order_id)
        )
        await db.commit()
    finally:
        await db.close()


async def get_total_orders() -> int:
    """Jami buyurtmalar soni."""
    db = await get_db()
    try:
        cursor = await db.execute("SELECT COUNT(*) FROM orders")
        row = await cursor.fetchone()
        return row[0] if row else 0
    finally:
        await db.close()


async def get_total_revenue() -> int:
    """Jami daromad (to'langan Stars yig'indisi)."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT COALESCE(SUM(total_stars), 0) FROM orders WHERE status = 'paid'"
        )
        row = await cursor.fetchone()
        return int(row[0]) if row else 0
    finally:
        await db.close()


async def get_total_stars() -> int:
    """Jami Stars soni (alias)."""
    return await get_total_revenue()


# ==================== ADMINS ====================

async def is_admin(telegram_id: int) -> bool:
    """Foydalanuvchi admin yoki superadmin ekanligini tekshirish."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT id FROM admins WHERE telegram_id = ?", (telegram_id,)
        )
        return await cursor.fetchone() is not None
    finally:
        await db.close()


async def add_admin(telegram_id: int, role: str = "admin") -> int:
    """Yangi admin qo'shish."""
    if role not in ("superadmin", "admin"):
        raise ValueError("Role faqat 'superadmin' yoki 'admin' bo'lishi mumkin")
    db = await get_db()
    try:
        cursor = await db.execute(
            "INSERT OR IGNORE INTO admins (telegram_id, role) VALUES (?, ?)",
            (telegram_id, role)
        )
        await db.commit()
        return cursor.lastrowid
    finally:
        await db.close()


async def remove_admin(telegram_id: int) -> None:
    """Adminni o'chirish."""
    db = await get_db()
    try:
        await db.execute("DELETE FROM admins WHERE telegram_id = ?", (telegram_id,))
        await db.commit()
    finally:
        await db.close()


async def get_all_admins() -> list[dict]:
    """Barcha adminlar ro'yxatini olish."""
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM admins ORDER BY id")
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


# ==================== STATISTICS & ANALYTICS ====================

async def get_stats() -> dict:
    """Admin panel uchun asosiy umumiy statistika."""
    db = await get_db()
    try:
        stats: dict[str, Any] = {}

        cursor = await db.execute("SELECT COUNT(*) FROM users")
        stats["total_users"] = (await cursor.fetchone())[0]

        cursor = await db.execute("SELECT COUNT(*) FROM products WHERE is_active = 1")
        stats["total_products"] = (await cursor.fetchone())[0]

        cursor = await db.execute("SELECT COUNT(*) FROM categories WHERE is_active = 1")
        stats["total_categories"] = (await cursor.fetchone())[0]

        cursor = await db.execute("SELECT COUNT(*) FROM orders")
        stats["total_orders"] = (await cursor.fetchone())[0]

        cursor = await db.execute(
            "SELECT COALESCE(SUM(total_stars), 0) FROM orders WHERE status = 'paid'"
        )
        stats["total_revenue_stars"] = (await cursor.fetchone())[0]

        cursor = await db.execute("SELECT COUNT(*) FROM orders WHERE status = 'paid'")
        stats["paid_orders"] = (await cursor.fetchone())[0]

        today = datetime.now().strftime("%Y-%m-%d")
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE DATE(created_at) = ?", (today,)
        )
        stats["today_users"] = (await cursor.fetchone())[0]

        week_start = (datetime.now() - timedelta(days=6)).strftime("%Y-%m-%d")
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE DATE(created_at) >= ?", (week_start,)
        )
        stats["weekly_users"] = (await cursor.fetchone())[0]

        return stats
    finally:
        await db.close()


async def get_today_users_count() -> int:
    """Bugun ro'yxatdan o'tgan foydalanuvchilar soni."""
    today = datetime.now().strftime("%Y-%m-%d")
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE DATE(created_at) = ?",
            (today,)
        )
        row = await cursor.fetchone()
        return row[0] if row else 0
    finally:
        await db.close()


async def get_weekly_users(days: int = 7) -> dict[str, int]:
    """Oxirgi N kunlik yangi foydalanuvchilar soni (kun: soni ko'rinishida)."""
    if days < 1:
        days = 1
    db = await get_db()
    try:
        start_date = (datetime.now() - timedelta(days=days - 1)).strftime("%Y-%m-%d")
        cursor = await db.execute(
            """SELECT DATE(created_at) as reg_date, COUNT(*) as cnt
               FROM users
               WHERE DATE(created_at) >= ?
               GROUP BY reg_date""",
            (start_date,)
        )
        rows = await cursor.fetchall()
        counts_by_date = {row[0]: row[1] for row in rows}

        result: dict[str, int] = {}
        for i in range(days - 1, -1, -1):
            date_obj = datetime.now() - timedelta(days=i)
            date_str = date_obj.strftime("%Y-%m-%d")
            day_label = date_obj.strftime("%d.%m")
            result[day_label] = counts_by_date.get(date_str, 0)
        return result
    finally:
        await db.close()


async def get_monthly_users() -> dict[str, int]:
    """Oxirgi 30 kunlik yangi foydalanuvchilar soni."""
    return await get_weekly_users(days=30)


async def get_today_orders() -> list[dict]:
    """Bugungi barcha zakazlarni olish."""
    today = datetime.now().strftime("%Y-%m-%d")
    db = await get_db()
    try:
        cursor = await db.execute(
            """SELECT o.*, p.name_ru as product_name_ru, p.name_en as product_name_en,
                      p.price_stars as product_price_stars
               FROM orders o
               JOIN products p ON o.product_id = p.id
               WHERE DATE(o.created_at) = ?
               ORDER BY o.created_at DESC""",
            (today,)
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        await db.close()


async def get_today_orders_count() -> int:
    """Bugungi zakazlar soni."""
    today = datetime.now().strftime("%Y-%m-%d")
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM orders WHERE DATE(created_at) = ?",
            (today,)
        )
        row = await cursor.fetchone()
        return row[0] if row else 0
    finally:
        await db.close()


async def get_today_total_sum() -> int:
    """Bugungi zakazlarning umumiy Stars miqdori."""
    today = datetime.now().strftime("%Y-%m-%d")
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT COALESCE(SUM(total_stars), 0) FROM orders WHERE DATE(created_at) = ? AND status = 'paid'",
            (today,)
        )
        row = await cursor.fetchone()
        return int(row[0]) if row else 0
    finally:
        await db.close()


async def get_today_stars() -> int:
    """Bugungi Stars soni (alias)."""
    return await get_today_total_sum()


async def get_today_hourly_orders() -> dict[int, int]:
    """Bugungi zakazlarni soatlar bo'yicha taqsimlash."""
    today = datetime.now().strftime("%Y-%m-%d")
    db = await get_db()
    try:
        cursor = await db.execute(
            """SELECT strftime('%H', created_at) as hour, COUNT(*) as cnt
               FROM orders
               WHERE DATE(created_at) = ?
               GROUP BY hour
               ORDER BY hour""",
            (today,)
        )
        rows = await cursor.fetchall()
        return {int(row[0]): row[1] for row in rows}
    finally:
        await db.close()


async def get_weekly_orders() -> dict[str, int]:
    """Oxirgi 7 kunlik zakazlar soni (kun: soni ko'rinishida)."""
    db = await get_db()
    try:
        result: dict[str, int] = {}
        for i in range(6, -1, -1):
            date_obj = datetime.now() - timedelta(days=i)
            date_str = date_obj.strftime("%Y-%m-%d")
            day_label = date_obj.strftime("%d.%m")
            cursor = await db.execute(
                "SELECT COUNT(*) FROM orders WHERE DATE(created_at) = ?",
                (date_str,)
            )
            row = await cursor.fetchone()
            result[day_label] = row[0] if row else 0
        return result
    finally:
        await db.close()


async def get_monthly_revenue() -> dict[str, int]:
    """Oxirgi 30 kunlik daromad (Stars)."""
    db = await get_db()
    try:
        result: dict[str, int] = {}
        for i in range(29, -1, -1):
            date_obj = datetime.now() - timedelta(days=i)
            date_str = date_obj.strftime("%Y-%m-%d")
            day_label = date_obj.strftime("%d.%m")
            cursor = await db.execute(
                """SELECT COALESCE(SUM(total_stars), 0) FROM orders
                   WHERE DATE(created_at) = ? AND status = 'paid'""",
                (date_str,)
            )
            row = await cursor.fetchone()
            result[day_label] = int(row[0]) if row else 0
        return result
    finally:
        await db.close()


async def get_category_sales(language: str = "ru") -> dict[str, int]:
    """Kategoriya bo'yicha sotuvlar soni."""
    col = "name_en" if language == "en" else "name_ru"
    db = await get_db()
    try:
        cursor = await db.execute(
            f"""SELECT c.{col}, COUNT(o.id) as cnt
                FROM orders o
                JOIN products p ON o.product_id = p.id
                JOIN categories c ON p.category_id = c.id
                GROUP BY c.id
                ORDER BY cnt DESC"""
        )
        rows = await cursor.fetchall()
        return {row[0]: row[1] for row in rows}
    finally:
        await db.close()


async def get_top_category(language: str = "ru") -> str:
    """Eng ko'p sotilgan kategoriya."""
    sales = await get_category_sales(language=language)
    if sales:
        top = max(sales, key=sales.get)  # type: ignore
        return f"{top} ({sales[top]} ta)"
    return "Ma'lumot yo'q"
