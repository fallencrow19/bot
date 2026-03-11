import asyncio
import logging
from database.session import AsyncSessionLocal
from database.crud import SourceCRUD, HeadlineCRUD
from bot.utils.parsers import get_parser
from bot.config import NEWS_SOURCES, COLLECTION_INTERVAL_MINUTES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsCollector:
    async def collect_all(self):
        """Собирает новости со всех источников"""
        async with AsyncSessionLocal() as db:
            # Проверяем и создаем источники если их нет
            for name, url in NEWS_SOURCES.items():
                await SourceCRUD.create_if_not_exists(db, name, url)
            
            sources = await SourceCRUD.get_all(db)
            
            tasks = []
            for source in sources:
                tasks.append(self.collect_from_source(db, source))
            
            await asyncio.gather(*tasks)
    
    async def collect_from_source(self, db, source):
        """Собирает новости из конкретного источника"""
        try:
            logger.info(f"Начинаю сбор новостей из {source.name}")
            parser = get_parser(source.name, source.url)
            headlines = await parser.parse()
            
            saved_count = 0
            for title, url, pub_date in headlines:
                await HeadlineCRUD.save_headline(db, source.id, title, url, pub_date)
                saved_count += 1
            
            logger.info(f"Собрано {saved_count} новостей из {source.name}")
        except Exception as e:
            logger.error(f"Ошибка при сборе новостей из {source.name}: {e}")
    
    async def run_periodically(self, interval_minutes: int = COLLECTION_INTERVAL_MINUTES):
        """Запускает сбор новостей с заданным интервалом"""
        logger.info(f"Запуск периодического сбора новостей (интервал: {interval_minutes} минут)")
        
        # Сразу выполняем первый сбор
        await self.collect_all()
        
        while True:
            logger.info(f"Ожидание {interval_minutes} минут до следующего сбора...")
            await asyncio.sleep(interval_minutes * 60)
            logger.info("Начинаю сбор новостей...")
            await self.collect_all()

if __name__ == "__main__":
    collector = NewsCollector()
    asyncio.run(collector.run_periodically())