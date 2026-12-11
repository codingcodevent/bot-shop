# 🛒 Telegram Bot — Onlayn Magazin Rejasi

## 📌 Umumiy Ma'lumot

| Parametr | Qiymat |
|---|---|
| **Bot turi** | Onlayn magazin (web-bot) |
| **Interfeys** | Faqat Telegram knopkalari (Mini App yo'q) |
| **Ma'lumotlar bazasi** | SQLite |
| **To'lov tizimi** | Telegram Stars |
| **Tillar** | 🇷🇺 Ruscha / 🇬🇧 Inglizcha |
| **Yo'nalishlar** | User Interface + Admin Panel |

---

## 🗄️ Ma'lumotlar Bazasi (SQLite) Strukturasi

```mermaid
erDiagram
    USERS {
        int id PK
        bigint telegram_id UK
        string first_name
        string last_name
        string phone
        string language "ru | en"
        string address_text
        float latitude
        float longitude
        datetime created_at
        datetime updated_at
    }

    CATEGORIES {
        int id PK
        string name_uz
        string name_ru
        string name_en
        boolean is_active
        int sort_order
        datetime created_at
    }

    PRODUCTS {
        int id PK
        int category_id FK
        string name_ru
        string name_en
        string description_ru
        string description_en
        int price_stars "Telegram Stars"
        string photo_file_id
        boolean is_active
        datetime created_at
    }

    ORDERS {
        int id PK
        int user_id FK
        int product_id FK
        int quantity
        int total_stars
        string status "pending | paid | delivered | cancelled"
        string telegram_payment_id
        datetime created_at
    }

    ADMINS {
        int id PK
        bigint telegram_id UK
        string role "superadmin | admin"
        datetime created_at
    }

    USERS ||--o{ ORDERS : "buyurtma beradi"
    PRODUCTS ||--o{ ORDERS : "buyurtma qilinadi"
    CATEGORIES ||--o{ PRODUCTS : "tegishli"
```

---

## 👤 USER INTERFACE — Foydalanuvchi Oqimi

### 1-Bosqich: Botni Ishga Tushirish (`/start`)

```mermaid
flowchart TD
    A["/start komandasi"] --> B{"Foydalanuvchi DB'da bormi?"}
    B -->|Ha| D["Asosiy Menyu ko'rsatiladi"]
    B -->|Yo'q| C["Til tanlash"]
    C --> C1["🇷🇺 Русский"]
    C --> C2["🇬🇧 English"]
    C1 --> E["Ro'yxatdan o'tish"]
    C2 --> E
```

> [!IMPORTANT]
> Agar foydalanuvchi allaqachon ro'yxatdan o'tgan bo'lsa, `/start` bosilganda to'g'ridan-to'g'ri asosiy menyuga o'tadi.

---

### 2-Bosqich: Ro'yxatdan O'tish (Registration)

```mermaid
flowchart TD
    E["Ro'yxatdan o'tish boshlanadi"] --> F["Ismingizni kiriting"]
    F --> G["Familiyangizni kiriting"]
    G --> H["📱 Kontaktni ulashing (Share Contact)"]
    H --> I{"Kontakt yuborildi?"}
    I -->|Ha| J["Telefon raqam saqlanadi"]
    I -->|Yo'q, matn yuborildi| K["Iltimos, kontaktni ulashing tugmasini bosing"]
    K --> H
    J --> L["✅ Ro'yxatdan muvaffaqiyatli o'tdingiz!"]
    L --> M["Asosiy Menyu"]
```

**Ro'yxatdan o'tish bosqichlari:**

| # | Bosqich | Turi | Validatsiya |
|---|---|---|---|
| 1 | Ism kiritish | Matnli xabar | Faqat harflar, 2-50 belgi |
| 2 | Familiya kiritish | Matnli xabar | Faqat harflar, 2-50 belgi |
| 3 | Telefon raqam | `KeyboardButton(request_contact=True)` | Faqat share contact orqali |

> [!NOTE]
> Telefon raqam **faqat** `Share Contact` tugmasi orqali qabul qilinadi. Matnli raqam qabul qilinmaydi — xavfsizlik va to'g'rilik uchun.

---

### 3-Bosqich: Asosiy Menyu (Reply Keyboard)

Ro'yxatdan o'tish tugagandan keyin **4 ta Reply Button** ko'rinadi:

```
┌─────────────────┬─────────────────┐
│  🛍 Mahsulotlar  │  👤 Profil       │
├─────────────────┼─────────────────┤
│  📦 Buyurtmalar  │  📍 Manzil       │
└─────────────────┴─────────────────┘
```

---

### 4-Bosqich: 🛍 Mahsulotlar

```mermaid
flowchart TD
    M["🛍 Mahsulotlar bosildi"] --> N["Kategoriyalar ro'yxati (Inline Keyboard)"]
    N --> N1["📚 Kitoblar"]
    N --> N2["📱 Telefonlar"]
    N --> N3["👕 Kiyimlar"]
    N1 --> O["Kategoriya ichidagi mahsulotlar"]
    N2 --> O
    N3 --> O
    O --> P["Mahsulot kartochkasi"]
    P --> Q{"Foydalanuvchi tanlovi"}
    Q -->|"🛒 Sotib olish"| R["Telegram Stars orqali to'lov"]
    Q -->|"⬅️ Orqaga"| O
    R --> S{"To'lov muvaffaqiyatlimi?"}
    S -->|Ha| T["✅ Buyurtma saqlandi"]
    S -->|Yo'q| U["❌ To'lov bekor qilindi"]
    T --> O
```

**Mahsulot kartochkasi tarkibi:**

```
┌─────────────────────────────────┐
│         [MAHSULOT RASMI]        │
├─────────────────────────────────┤
│ 📖 Nomi: Python Dasturlash     │
│ 💰 Narxi: ⭐ 150 Stars         │
│                                 │
│ 📝 Python dasturlash tili      │
│ bo'yicha to'liq qo'llanma.     │
│ Boshlang'ichdan ilg'orgacha.   │
├─────────────────────────────────┤
│  [🛒 Sotib olish]  [⬅️ Orqaga] │
└─────────────────────────────────┘
```

> [!TIP]
> Mahsulotlar ro'yxatida sahifalash (pagination) bo'lishi kerak — har sahifada 5 ta mahsulot, `◀️ Oldingi | Keyingi ▶️` tugmalari bilan.

**Telegram Stars To'lov Jarayoni:**

| # | Qadam | Texnik bajarish |
|---|---|---|
| 1 | "Sotib olish" bosiladi | `send_invoice()` — Telegram Stars invoice yuboriladi |
| 2 | Foydalanuvchi tasdiqlaydi | Telegram to'lov oynasi ochiladi |
| 3 | Pre-checkout query | `answer_pre_checkout_query()` — tekshirish |
| 4 | To'lov amalga oshadi | `successful_payment` handler — buyurtma DB'ga yoziladi |

---

### 5-Bosqich: 👤 Profil

```mermaid
flowchart TD
    PR["👤 Profil bosildi"] --> PR1["Profil ma'lumotlari ko'rsatiladi"]
    PR1 --> PR2["Inline tugmalar"]
    PR2 --> PR3["✏️ Ismni o'zgartirish"]
    PR2 --> PR4["✏️ Familiyani o'zgartirish"]
    PR2 --> PR5["📍 Manzilni o'zgartirish"]
    PR3 --> PR6["Yangi ism kiriting"]
    PR4 --> PR7["Yangi familiya kiriting"]
    PR5 --> PR8["Yangi manzil kiriting + lokatsiya"]
    PR6 --> PR9["✅ Yangilandi"]
    PR7 --> PR9
    PR8 --> PR9
    PR9 --> PR1
```

**Profil xabari ko'rinishi:**

```
👤 Sizning profilingiz:

📛 Ism: Alisher
📛 Familiya: Karimov
📱 Telefon: +998901234567
📍 Manzil: Toshkent, Chilonzor 9
🌐 Til: Русский
📅 Ro'yxatdan o'tgan: 2026-11-16

────────────────
[✏️ Ismni o'zgartirish]
[✏️ Familiyani o'zgartirish]
[📍 Manzilni o'zgartirish]
```

---

### 6-Bosqich: 📦 Buyurtmalar

```mermaid
flowchart TD
    BU["📦 Buyurtmalar bosildi"] --> BU1{"Buyurtmalar bormi?"}
    BU1 -->|Ha| BU2["Buyurtmalar ro'yxati"]
    BU1 -->|Yo'q| BU3["📭 Hozircha buyurtmalar yo'q"]
    BU2 --> BU4["Har bir buyurtma alohida xabar"]
```

**Buyurtma kartochkasi:**

```
📦 Buyurtma #1024

📖 Mahsulot: Python Dasturlash
💰 Narx: ⭐ 150 Stars
📅 Sana: 2026-11-16 14:30
📊 Status: ✅ To'langan

────────────────
```

**Buyurtma statuslari:**

| Status | Emoji | Tavsif |
|---|---|---|
| `pending` | ⏳ | Kutilmoqda |
| `paid` | ✅ | To'langan |
| `delivered` | 📬 | Yetkazilgan |
| `cancelled` | ❌ | Bekor qilingan |

---

### 7-Bosqich: 📍 Manzil (Lokatsiya)

```mermaid
flowchart TD
    LO["📍 Manzil bosildi"] --> LO1{"Manzil bormi?"}
    LO1 -->|Ha| LO2["Joriy manzil ko'rsatiladi"]
    LO1 -->|Yo'q| LO3["Manzil kiriting"]
    LO2 --> LO4["[📍 Manzilni o'zgartirish]"]
    LO4 --> LO3
    LO3 --> LO5["Yozma manzil qabul qilindi"]
    LO5 --> LO6["📍 Endi Telegram lokatsiyangizni yuboring"]
    LO6 --> LO7{"Lokatsiya yuborildi?"}
    LO7 -->|Ha| LO8["✅ Manzil saqlandi"]
    LO7 -->|Boshqa xabar| LO9["❌ Iltimos, lokatsiya yuboring"]
    LO9 --> LO6
    LO8 --> LO10["Asosiy Menyu"]
```

> [!IMPORTANT]
> **Xabar filtrlash:** Manzil kiritish jarayonida faqat tegishli xabar turlari qabul qilinadi:
> - Yozma manzil bosqichida — faqat matn
> - Lokatsiya bosqichida — faqat `location` tipidagi xabar
> - Boshqa barcha xabarlar (rasm, video, stiker va h.k.) rad etiladi

---

## 🔐 ADMIN PANEL — Boshqaruv Paneli

> [!NOTE]
> Admin panel alohida bo'lib, keyingi bosqichda batafsil ishlab chiqiladi. Quyida asosiy funksiyalar ko'rsatilgan.

### Admin Asosiy Menyu

```
┌─────────────────────────────────┐
│       🔐 Admin Panel            │
├─────────────────┬───────────────┤
│ 📁 Kategoriyalar │ 📦 Mahsulotlar │
├─────────────────┼───────────────┤
│ 👥 Foydalanuvchilar │ 📊 Statistika │
├─────────────────┼───────────────┤
│ 📋 Buyurtmalar   │ ⚙️ Sozlamalar  │
└─────────────────┴───────────────┘
```

### Admin Funksiyalari (Qisqacha)

| Funksiya | Tavsif |
|---|---|
| **📁 Kategoriyalar** | Qo'shish, o'zgartirish, o'chirish, tartibni o'zgartirish |
| **📦 Mahsulotlar** | CRUD — rasm, nom, narx, tavsif, kategoriya |
| **📋 Buyurtmalar** | Barcha buyurtmalarni ko'rish, statusini o'zgartirish |
| **👥 Foydalanuvchilar** | Foydalanuvchilar ro'yxati, bloklash |
| **📊 Statistika** | Umumiy sotuvlar, foydalanuvchilar soni, daromad |
| **⚙️ Sozlamalar** | Admin qo'shish/o'chirish |

---

## 📁 Loyiha Fayl Strukturasi

```
bot_shop/
├── bot.py                    # Asosiy bot fayli — ishga tushirish
├── config.py                 # Sozlamalar (TOKEN, ADMIN_IDS va h.k.)
├── requirements.txt          # Kutubxonalar
│
├── database/
│   ├── __init__.py
│   ├── db.py                 # SQLite ulanish va jadvallar yaratish
│   └── models.py             # DB CRUD operatsiyalari
│
├── handlers/
│   ├── __init__.py
│   ├── start.py              # /start, til tanlash
│   ├── registration.py       # Ro'yxatdan o'tish (FSM)
│   ├── main_menu.py          # Asosiy menyu handler
│   ├── products.py           # Kategoriyalar va mahsulotlar
│   ├── profile.py            # Profil ko'rish va tahrirlash
│   ├── orders.py             # Buyurtmalar ro'yxati
│   ├── location.py           # Manzil kiritish
│   └── payment.py            # Telegram Stars to'lov
│
├── handlers/admin/
│   ├── __init__.py
│   ├── admin_menu.py         # Admin asosiy menyu
│   ├── category_mgmt.py      # Kategoriya boshqaruvi
│   ├── product_mgmt.py       # Mahsulot boshqaruvi
│   ├── order_mgmt.py         # Buyurtma boshqaruvi
│   └── stats.py              # Statistika
│
├── keyboards/
│   ├── __init__.py
│   ├── reply_kb.py           # Reply Keyboard tugmalari
│   └── inline_kb.py          # Inline Keyboard tugmalari
│
├── utils/
│   ├── __init__.py
│   ├── i18n.py               # Til tarjimalari (ru/en)
│   └── filters.py            # Xabar filtrlari
│
├── locales/
│   ├── ru.json               # Ruscha tarjimalar
│   └── en.json               # Inglizcha tarjimalar
│
└── data/
    └── shop.db               # SQLite database fayli
```

---

## 🛠 Texnologiyalar

| Texnologiya | Versiya | Maqsad |
|---|---|---|
| **Python** | 3.11+ | Asosiy dasturlash tili |
| **aiogram** | 3.x | Telegram Bot framework |
| **aiosqlite** | latest | Async SQLite drayver |
| **SQLite** | 3 | Ma'lumotlar bazasi |

---

## 🔄 FSM (Finite State Machine) — Holatlar

Bot turli bosqichlarda foydalanuvchi holatini kuzatib boradi:

| State guruhi | Holatlar | Tavsif |
|---|---|---|
| **Registration** | `waiting_first_name` | Ism kutilmoqda |
| | `waiting_last_name` | Familiya kutilmoqda |
| | `waiting_contact` | Kontakt kutilmoqda |
| **Location** | `waiting_address_text` | Yozma manzil kutilmoqda |
| | `waiting_location` | Telegram lokatsiya kutilmoqda |
| **Profile Edit** | `editing_first_name` | Yangi ism kutilmoqda |
| | `editing_last_name` | Yangi familiya kutilmoqda |
| | `editing_address` | Yangi manzil kutilmoqda |
| | `editing_location` | Yangi lokatsiya kutilmoqda |
| **Admin** | `adding_category` | Kategoriya nomi kutilmoqda |
| | `adding_product_*` | Mahsulot ma'lumotlari (5 bosqich) |

---

## ⚡ Xabar Filtrlash Qoidalari

| Holat | Qabul qilinadigan xabar | Rad etiladigan xabar |
|---|---|---|
| Ism/Familiya kiritish | Faqat matn (harflar) | Raqamlar, emoji, media |
| Kontakt ulashish | Faqat `contact` | Matn, media |
| Yozma manzil | Faqat matn | Media, stiker |
| Lokatsiya yuborish | Faqat `location` | Matn, media |
| Mahsulot qo'shish (admin) | Bosqichga qarab | Noto'g'ri format |

---

## 📋 Ishlab Chiqish Tartibi

```mermaid
flowchart LR
    A["1️⃣ Loyiha asosi\nConfig, DB, struktura"] --> B["2️⃣ Til tanlash\n+ Ro'yxatdan o'tish"]
    B --> C["3️⃣ Asosiy menyu\n+ Profil"]
    C --> D["4️⃣ Manzil\n(Lokatsiya)"]
    D --> E["5️⃣ Mahsulotlar\n+ Kategoriyalar"]
    E --> F["6️⃣ Telegram Stars\nTo'lov"]
    F --> G["7️⃣ Buyurtmalar\nro'yxati"]
    G --> H["8️⃣ Admin Panel"]
    H --> I["9️⃣ Test va\noptimizatsiya"]
```

| Bosqich | Tavsif | Taxminiy vaqt |
|---|---|---|
| 1 | Loyiha strukturasi, config, DB yaratish | — |
| 2 | `/start`, til tanlash, FSM registratsiya | — |
| 3 | Asosiy menyu, profil ko'rish/tahrirlash | — |
| 4 | Manzil kiritish (yozma + lokatsiya) | — |
| 5 | Kategoriyalar, mahsulotlar ko'rsatish (pagination) | — |
| 6 | Telegram Stars to'lov integratsiyasi | — |
| 7 | Buyurtmalar ro'yxati va statuslari | — |
| 8 | Admin panel (CRUD) | — |
| 9 | Xabar filtrlash, xatolarni bartaraf etish, test | — |

---

> [!WARNING]
> **Telegram Stars to'lov** uchun bot tokenini **@BotFather** orqali olish va to'lov funksiyasini yoqish kerak. Stars faqat raqamli mahsulotlar uchun ishlaydi.
