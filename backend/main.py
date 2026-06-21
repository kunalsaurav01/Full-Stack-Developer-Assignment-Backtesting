from fastapi import FastAPI
from app.api import router as api_router

app = FastAPI(title="Equity Backtest API")
app.include_router(api_router, prefix="/api")
