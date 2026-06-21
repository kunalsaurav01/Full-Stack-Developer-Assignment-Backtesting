# backend/app/api.py
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from .schemas import BacktestConfig, Frequency  # ← only the objects that really exist
from .backtest import run_backtest
from .models import Stock
from .db import SessionLocal

router = APIRouter()


def get_db():
    """FastAPI dependency that yields a DB session and closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/stocks", response_model=list[str])
def list_stocks(db: Session = Depends(get_db)):
    """
    Return all ticker symbols stored in the DB.
    The UI uses this to populate the ticker‑dropdown.
    """
    tickers = db.query(Stock.ticker).order_by(Stock.ticker).all()
    return [t[0] for t in tickers]


@router.post("/run")
def run_backtest_endpoint(cfg: BacktestConfig):
    """
    Receive a BacktestConfig payload, execute the engine, and return the results.
    Any exception is turned into a 500 HTTP error so the UI can show a friendly message.
    """
    try:
        result = run_backtest(cfg)
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
