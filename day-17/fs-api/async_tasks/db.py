import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import event
from day10.db import Base
url=os.getenv('ASYNC_DATABASE_URL','sqlite+aiosqlite:///async_tasks.db')
engine=create_async_engine(url)
if url.startswith('sqlite'):
    @event.listens_for(engine.sync_engine,'connect')
    def fk(conn,_): conn.execute('PRAGMA foreign_keys=ON')
Session=async_sessionmaker(engine,expire_on_commit=False)
async def db():
    async with Session() as session: yield session
