import asyncio
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.db import engine, Base
from app.routers import post_router, user_router, auth_router


@asynccontextmanager
async def init_db(_: FastAPI):
    loop = asyncio.get_running_loop()
    with ThreadPoolExecutor() as pool:
        await loop.run_in_executor(pool, Base.metadata.create_all, engine)
    yield


app = FastAPI(lifespan=init_db)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(post_router)


@app.get("/health")
def root():
    return {"status": "available"}
