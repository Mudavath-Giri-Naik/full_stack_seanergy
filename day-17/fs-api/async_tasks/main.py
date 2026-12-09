import asyncio,time
from contextlib import asynccontextmanager
from fastapi import FastAPI,HTTPException
from sqlalchemy import text
from async_tasks.db import engine,Base
from async_tasks import auth,tasks,ai
@asynccontextmanager
async def lifespan(app):
    async with engine.begin() as conn:await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()
app=FastAPI(lifespan=lifespan,title='Async tasks exercise')
for module in (auth,tasks,ai):app.include_router(module.router)
@app.get('/benchmark/before')
async def before():
    # Deliberately blocks the event loop; only a controlled exercise endpoint.
    async with engine.connect() as conn:
        time.sleep(.05);await conn.execute(text('SELECT 1'))
    return {'ok':True}
@app.get('/benchmark/after')
async def after():
    async with engine.connect() as conn:
        await asyncio.sleep(.05);await conn.execute(text('SELECT 1'))
    return {'ok':True}
