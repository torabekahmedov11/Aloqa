import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 1059197464))
DB_URL = os.getenv("DB_URL", "sqlite+aiosqlite:///db.sqlite3")
CONTACT_USERNAME = os.getenv("CONTACT_USERNAME", "Temur_ahmedovv")
