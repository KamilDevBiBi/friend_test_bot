import asyncio

from aiogram import Bot, Dispatcher

from app.handlers import router
from config_reader import config
from app.middlewares.db_session import DBSessionMiddleware

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.database.models import Base

engine = create_async_engine(config.DB_URL.get_secret_value())
sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
async def main():

    bot = Bot(token= config.BOT_TOKEN.get_secret_value())
    dp = Dispatcher()

    @dp.startup()
    async def on_startup():
        await bot.delete_webhook(True)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    @dp.shutdown()
    async def on_shutdown(session: AsyncSession):
        await session.close()

    middleware_instance = DBSessionMiddleware(session_pool=sessionmaker)
    dp.message.middleware(middleware_instance)
    dp.callback_query.middleware(middleware_instance)

    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())




