import yfinance as yf
import pandas as pd
import datetime as dt
from tqdm.asyncio import tqdm_asyncio
import asyncio

# ----------------------------------------------------------------------
# 1️⃣ Helper to fetch the 100 most‑liquid Indian stocks
# ----------------------------------------------------------------------
def get_top_indian_tickers(limit: int = 100) -> list[str]:
    """
    Uses the NSE ticker list from yfinance (`^NSEI` constituents) and returns a
    list of ticker symbols in Yahoo‑Finance format (e.g. "RELIANCE.NS").
    """
    # The index symbol for NSE is "^NSEI". We fetch its constituents via yfinance
    # which returns a dataframe with column "Symbol".
    index = yf.Ticker("^NSEI")
    constituents = index.constituents  # dict {symbol: weight}
    # sort by weight descending and keep front `limit`
    sorted_symbols = sorted(constituents.items(), key=lambda kv: kv[1], reverse=True)
    top_symbols = [sym + ".NS" for sym, _ in sorted_symbols[:limit]]
    return top_symbols


# ----------------------------------------------------------------------
# 2️⃣ Download price + fundamental data for a single ticker
# ----------------------------------------------------------------------
async def download_one(ticker: str):
    """
    Returns two DataFrames:
    - price_df: OHLCV daily (index = Timestamp)
    - fund_df: Fundamental snapshots (index = report date)
    """
    # price
    price_df = yf.download(ticker, period="max", interval="1d", progress=False)
    price_df = price_df.dropna(subset=["Close"])

    # fundamentals – yahoo returns a dict of DataFrames
    info = yf.Ticker(ticker)
    # `balancesheet`, `cashflow`, `financials` are each DataFrames with dates as columns.
    # For simplicity we will pull a small set of ratios from `info.info`
    # (these are static but updated nightly by Yahoo)
    fundamentals = {
        "marketCap": info.info.get("marketCap"),
        "trailingPE": info.info.get("trailingPE"),
        "priceToBook": info.info.get("priceToBook"),
        "returnOnCapitalEmployed": info.info.get("returnOnEquity"),  # approximation
        "netIncome": info.info.get("netIncomeToCommon"),
        "returnOnEquity": info.info.get("returnOnEquity"),
    }
    fund_df = pd.DataFrame([fundamentals])
    fund_df.index = [pd.Timestamp.today()]   # use today as report date placeholder
    return price_df, fund_df


# ----------------------------------------------------------------------
# 3️⃣ Bulk downloader with asyncio
# ----------------------------------------------------------------------
async def download_bulk(tickers: list[str]):
    results = {}
    async def _wrapper(t):
        price, fund = await download_one(t)
        results[t] = (price, fund)

    await tqdm_asyncio.gather(*[_wrapper(t) for t in tickers])
    return results


# ----------------------------------------------------------------------
# 4️⃣ Synchronous wrapper for CLI usage
# ----------------------------------------------------------------------
def download_data(ticker: str):
    """
    Simple sync wrapper that returns price & fundamental df for a ticker.
    Useful for quick manual testing.
    """
    return asyncio.run(download_one(ticker))
