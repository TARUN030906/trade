import asyncio
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from core.database.session import db_manager
from core.models.foundation import SystemSetting
from core.models.market import Exchange, AssetClass, Timeframe

async def seed_data(session: AsyncSession):
    # Seed system settings
    settings_to_seed = [
        SystemSetting(key="max_open_orders_per_account", value="100", description="Limit on active pending orders"),
        SystemSetting(key="maintenance_mode", value="false", description="Put api gateway into read-only mode"),
    ]
    for setting in settings_to_seed:
        stmt = select(SystemSetting).where(SystemSetting.key == setting.key)
        res = await session.execute(stmt)
        if not res.scalars().first():
            session.add(setting)

    # Seed exchanges
    exchanges = [
        Exchange(name="New York Stock Exchange", code="NYSE", country="USA", timezone="EST"),
        Exchange(name="Nasdaq Stock Market", code="NASDAQ", country="USA", timezone="EST"),
    ]
    for ex in exchanges:
        stmt = select(Exchange).where(Exchange.code == ex.code)
        res = await session.execute(stmt)
        if not res.scalars().first():
            session.add(ex)

    # Seed asset classes
    assets = [
        AssetClass(name="EQUITY", description="Common shares and exchange-traded equity funds"),
        AssetClass(name="OPTION", description="Standardized equity and index options contracts"),
    ]
    for asset in assets:
        stmt = select(AssetClass).where(AssetClass.name == asset.name)
        res = await session.execute(stmt)
        if not res.scalars().first():
            session.add(asset)

    # Seed timeframes
    tf_list = [
        Timeframe(code="1m", minutes=1),
        Timeframe(code="5m", minutes=5),
        Timeframe(code="1h", minutes=60),
        Timeframe(code="1D", minutes=1440),
    ]
    for tf in tf_list:
        stmt = select(Timeframe).where(Timeframe.code == tf.code)
        res = await session.execute(stmt)
        if not res.scalars().first():
            session.add(tf)

    await session.commit()
    print("Seed mapping executed successfully.")

if __name__ == "__main__":
    async def run_seed():
        async_session = db_manager.get_sessionmaker()
        async with async_session() as session:
            await seed_data(session)
    asyncio.run(run_seed())
