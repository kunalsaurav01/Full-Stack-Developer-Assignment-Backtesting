from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Index
from sqlalchemy.orm import relationship
from .db import Base


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=True)

    fundamentals = relationship("Fundamental", back_populates="stock", cascade="all, delete-orphan")
    prices = relationship("Price", back_populates="stock", cascade="all, delete-orphan")


class Price(Base):
    __tablename__ = "prices"
    __table_args__ = (Index("ix_price_stock_date", "stock_id", "date"),)

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    date = Column(Date, nullable=False)
    open = Column(Float, nullable=True)
    high = Column(Float, nullable=True)
    low = Column(Float, nullable=True)
    close = Column(Float, nullable=True)
    volume = Column(Float, nullable=True)

    stock = relationship("Stock", back_populates="prices")


class Fundamental(Base):
    __tablename__ = "fundamentals"
    __table_args__ = (Index("ix_fund_stock_report", "stock_id", "report_date"),)

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    report_date = Column(Date, nullable=False)

    market_cap = Column(Float, nullable=True)
    pe = Column(Float, nullable=True)
    pb = Column(Float, nullable=True)
    roce = Column(Float, nullable=True)
    pat = Column(Float, nullable=True)
    roe = Column(Float, nullable=True)

    stock = relationship("Stock", back_populates="fundamentals")
