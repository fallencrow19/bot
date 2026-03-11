import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в переменных окружения")

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:password@db:5432/newsbot")

NEWS_SOURCES = {
    "bloomberg": "https://www.bloomberg.com/europe",
    "kommersant": "https://www.kommersant.ru/",
    "reuters": "https://www.reuters.com/",
    "rbc": "https://www.rbc.ru/"
}

# Настройки парсинга
REQUEST_TIMEOUT = 10
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
COLLECTION_INTERVAL_MINUTES = 30  # Интервал сбора новостей