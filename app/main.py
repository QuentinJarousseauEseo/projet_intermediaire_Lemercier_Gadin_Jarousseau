from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import db_manager
from app.routers import movies, ratings


@asynccontextmanager
async def lifespan(app: FastAPI):
    db_manager.connect()
    try:
        yield
    finally:
        db_manager.close()


app = FastAPI(
    title="Movies API (MongoDB + Neo4j)",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(movies.router)
app.include_router(ratings.router)