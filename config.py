import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

# Admin Telegram ID'lari
raw_admins = os.getenv("ADMIN_IDS", "5065091729")
ADMIN_IDS: list[int] = [
    int(x.strip()) for x in raw_admins.split(",") if x.strip().isdigit()
]
if 5065091729 not in ADMIN_IDS:
    ADMIN_IDS.append(5065091729)
