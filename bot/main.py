import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from bot.config import BOT_TOKEN
from bot.handlers import commands, news, subscription
from database.session import engine
from database.models import Base
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def on_startup():
    """Действия при запуске бота"""
    logger.info("Создание таблиц базы данных...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Таблицы созданы успешно")

async def on_shutdown():
    """Действия при остановке бота"""
    logger.info("Остановка бота...")
    await engine.dispose()

async def main():
    """Главная функция запуска бота"""
    logger.info("Запуск бота...")
    
    # Инициализация бота и диспетчера
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    
    # Подключаем роутеры
    dp.include_router(commands.router)
    dp.include_router(news.router)
    dp.include_router(subscription.router)
    
    # Запускаем фоновую задачу для рассылки
    asyncio.create_task(subscription.send_subscription_news(bot))
    
    # Запускаем при старте
    await on_startup()
    
    try:
        # Запускаем поллинг
        await dp.start_polling(bot)
    finally:
        await on_shutdown()

if __name__ == "__main__":
    asyncio.run(main())