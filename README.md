# bot-shop

Telegram Stars to'lov tizimiga asoslangan onlayn do'kon Telegram boti (`aiogram 3` + `aiosqlite` + `matplotlib`).

## Asosiy imkoniyatlar

- **Foydalanuvchi oqimi**: til tanlash, ro'yxatdan o'tish (`Share Contact`), kategoriyalar va mahsulotlar katalogi (sahifalash bilan), Telegram Stars orqali to'lov, profil va manzil boshqaruvi, buyurtmalar tarixi.
- **Admin panel (`/admin`)**: kategoriya va mahsulotlar CRUD, buyurtmalar statusini boshqarish, statistika hamda `matplotlib` diagrammalari (foydalanuvchilar qo'shilishi, buyurtmalar dinamikasi, daromad, kategoriyalar taqsimoti, umumiy analitik diagramma).

## Ishga tushirish

1. Kutubxonalarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```

2. `.env` faylini yarating va quyidagi o'zgaruvchilarni kiriting:
   ```env
   BOT_TOKEN=your_telegram_bot_token
   ADMIN_IDS=5065091729
   ```

3. Botni ishga tushiring:
   ```bash
   python bot.py
   ```
