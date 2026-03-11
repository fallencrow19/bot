from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, and_, UniqueConstraint
from sqlalchemy.orm import selectinload
from typing import Optional, List
from database.models import User, Source, Headline, Subscription
from datetime import datetime

class UserCRUD:
    @staticmethod
    async def get_or_create(db: AsyncSession, telegram_id: int, **kwargs) -> User:
        """Получает пользователя или создает нового"""
        stmt = select(User).where(User.telegram_id == telegram_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            user = User(telegram_id=telegram_id, **kwargs)
            db.add(user)
            await db.commit()
            await db.refresh(user)
        
        return user
    
    @staticmethod
    async def update_settings(db: AsyncSession, telegram_id: int, **kwargs) -> User:
        """Обновляет настройки пользователя"""
        stmt = update(User).where(User.telegram_id == telegram_id).values(**kwargs)
        await db.execute(stmt)
        await db.commit()
        
        stmt = select(User).where(User.telegram_id == telegram_id)
        result = await db.execute(stmt)
        return result.scalar_one()

class SourceCRUD:
    @staticmethod
    async def get_all(db: AsyncSession) -> List[Source]:
        """Получает все активные источники"""
        result = await db.execute(select(Source).where(Source.is_active == True))
        return result.scalars().all()
    
    @staticmethod
    async def get_by_name(db: AsyncSession, name: str) -> Optional[Source]:
        """Получает источник по имени"""
        result = await db.execute(select(Source).where(Source.name == name))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def create_if_not_exists(db: AsyncSession, name: str, url: str) -> Source:
        """Создает источник если его нет"""
        stmt = select(Source).where(Source.name == name)
        result = await db.execute(stmt)
        source = result.scalar_one_or_none()
        
        if not source:
            source = Source(name=name, url=url, is_active=True)
            db.add(source)
            await db.commit()
            await db.refresh(source)
        
        return source

class HeadlineCRUD:
    @staticmethod
    async def save_headline(db: AsyncSession, source_id: int, title: str, url: str, published_at: datetime = None) -> Headline:
        """Сохраняет заголовок новости"""
        # Проверяем, есть ли уже такой заголовок
        stmt = select(Headline).where(Headline.url == url)
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()
        
        if existing:
            return existing
        
        headline = Headline(
            source_id=source_id,
            title=title,
            url=url,
            published_at=published_at or datetime.now()
        )
        db.add(headline)
        await db.commit()
        await db.refresh(headline)
        return headline