from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, func
from db.base_models import Base, User, Withdrawal, RefLink, Channel, BotSettings, CaptchaCache
from typing import Optional, List

engine = create_async_engine("sqlite+aiosqlite:///bot.db", echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_session() as session:
        result = await session.execute(select(BotSettings))
        if not result.scalar_one_or_none():
            session.add(BotSettings())
            await session.commit()

async def get_user(user_id: int) -> Optional[User]:
    async with async_session() as session:
        return await session.get(User, user_id)

async def create_user(user_id: int, username: str = None, refr_id: int = None, ref_link_id: int = None) -> User:
    async with async_session() as session:
        user = User(id=user_id, username=username, refr_id=refr_id, ref_link_id=ref_link_id)
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user

async def update_user_balance(user_id: int, amount: int):
    async with async_session() as session:
        user = await session.get(User, user_id)
        if user:
            user.balance += amount
            if amount > 0:
                user.total_earned += amount
            await session.commit()

async def add_captcha_solved(user_id: int, reward: int):
    async with async_session() as session:
        user = await session.get(User, user_id)
        if user:
            user.balance += reward
            user.total_earned += reward
            user.captchas_solved += 1
            await session.commit()

async def set_user_balance(user_id: int, balance: int):
    async with async_session() as session:
        user = await session.get(User, user_id)
        if user:
            user.balance = balance
            await session.commit()

async def get_referrals_count(user_id: int) -> int:
    async with async_session() as session:
        result = await session.execute(
            select(func.count(User.id)).where(User.refr_id == user_id)
        )
        return result.scalar() or 0

async def get_referrals(user_id: int) -> List[User]:
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.refr_id == user_id)
        )
        return result.scalars().all()

async def create_withdrawal(user_id: int, amount: int, card_number: str) -> Withdrawal:
    async with async_session() as session:
        user = await session.get(User, user_id)
        if user:
            user.balance -= amount
        withdrawal = Withdrawal(user_id=user_id, amount=amount, card_number=card_number)
        session.add(withdrawal)
        await session.commit()
        return withdrawal

async def get_user_withdrawals(user_id: int) -> List[Withdrawal]:
    async with async_session() as session:
        result = await session.execute(
            select(Withdrawal).where(Withdrawal.user_id == user_id).order_by(Withdrawal.created_at.desc())
        )
        return result.scalars().all()

async def create_ref_link(name: str, code: str) -> RefLink:
    async with async_session() as session:
        link = RefLink(name=name, code=code)
        session.add(link)
        await session.commit()
        return link

async def get_ref_link_by_code(code: str) -> Optional[RefLink]:
    async with async_session() as session:
        result = await session.execute(select(RefLink).where(RefLink.code == code))
        return result.scalar_one_or_none()

async def increment_ref_link_registrations(link_id: int):
    async with async_session() as session:
        link = await session.get(RefLink, link_id)
        if link:
            link.registrations += 1
            await session.commit()

async def get_all_ref_links() -> List[RefLink]:
    async with async_session() as session:
        result = await session.execute(select(RefLink))
        return result.scalars().all()

async def add_channel(channel_id: int, channel_name: str, channel_url: str) -> Channel:
    async with async_session() as session:
        channel = Channel(channel_id=channel_id, channel_name=channel_name, channel_url=channel_url)
        session.add(channel)
        await session.commit()
        return channel

async def remove_channel(channel_id: int):
    async with async_session() as session:
        result = await session.execute(select(Channel).where(Channel.channel_id == channel_id))
        channel = result.scalar_one_or_none()
        if channel:
            await session.delete(channel)
            await session.commit()

async def get_all_channels() -> List[Channel]:
    async with async_session() as session:
        result = await session.execute(select(Channel))
        return result.scalars().all()

async def get_settings() -> BotSettings:
    async with async_session() as session:
        result = await session.execute(select(BotSettings))
        return result.scalar_one()

async def update_settings(**kwargs):
    async with async_session() as session:
        result = await session.execute(select(BotSettings))
        settings = result.scalar_one()
        for key, value in kwargs.items():
            setattr(settings, key, value)
        await session.commit()

async def get_total_users() -> int:
    async with async_session() as session:
        result = await session.execute(select(func.count(User.id)))
        return result.scalar() or 0

async def get_all_users() -> List[User]:
    async with async_session() as session:
        result = await session.execute(select(User))
        return result.scalars().all()

async def add_captcha_to_cache(file_id: str, answer: str):
    async with async_session() as session:
        captcha = CaptchaCache(file_id=file_id, answer=answer)
        session.add(captcha)
        await session.commit()

async def get_free_captcha() -> Optional[CaptchaCache]:
    async with async_session() as session:
        result = await session.execute(
            select(CaptchaCache).where(CaptchaCache.is_used == False).limit(1)
        )
        captcha = result.scalar_one_or_none()
        if captcha:
            captcha.is_used = True
            await session.commit()
            await session.refresh(captcha)
        return captcha

async def get_free_captcha_count() -> int:
    async with async_session() as session:
        result = await session.execute(
            select(func.count(CaptchaCache.id)).where(CaptchaCache.is_used == False)
        )
        return result.scalar() or 0

async def reset_captcha(captcha_id: int):
    async with async_session() as session:
        captcha = await session.get(CaptchaCache, captcha_id)
        if captcha:
            captcha.is_used = False
            await session.commit()