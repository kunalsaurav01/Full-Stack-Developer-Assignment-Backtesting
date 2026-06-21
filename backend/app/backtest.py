import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from .db import SessionLocal
from .models import Stock, Price, Fundamental
from .schemas import BacktestConfig, RankSpec, Frequency, Weighting, FilterSpec
from .utils import get_rebalance_dates


class BacktestResult:
    """Simple container – will be turned into dict for JSON."""
    def __init__(self):
        self.equity_curve = []          # list of (date, equity)
        self.drawdown_curve = []        # list of (date, drawdown%)
        self.metrics = {}               # CAGR, Sharpe, MaxDD
        self.portfolio_history = []     # each rebalance snapshot
        self.top_winners = []           # (ticker, return)
        self.top_losers = []


def _load_fundamentals(session: Session, date: datetime, filters: FilterSpec) -> pd.DataFrame:
    """
    Pull the most‑recent fundamental row *on or before* given date for every stock,
    apply the filter, and return a tidy DataFrame indexed by ticker.
    """
    sub = (
        session.query(Fundamental, Stock.ticker)
        .join(Stock, Fundamental.stock_id == Stock.id)
        .filter(Fundamental.report_date <= date)
        .order_by(Fundamental.stock_id, Fundamental.report_date.desc())
        .distinct(Fundamental.stock_id)
        .subquery()
    )
    q = session.query(
        sub.c.ticker,
        sub.c.market_cap,
        sub.c.roce,
        sub.c.pat,
        sub.c.pe,
        sub.c.pb,
        sub.c.roe,
        sub.c.report_date,
    )
    df = pd.read_sql(q.statement, session.bind, index_col="ticker")

    # Apply filters (ignore NaNs)
    if filters.market_cap_min is not None:
        df = df[df.market_cap >= filters.market_cap_min]
    if filters.market_cap_max is not None:
        df = df[df.market_cap <= filters.market_cap_max]
    if filters.roce_min is not None:
        df = df[df.roce >= filters.roce_min]
    if filters.pat_min is not None:
        df = df[df.pat >= filters.pat_min]

    return df


def _load_prices(session: Session, tickers: List[str], start: datetime, end: datetime) -> pd.DataFrame:
    """Return price panel: rows=dates, columns=tickers, values=close."""
    q = (
        session.query(Price.date, Stock.ticker, Price.close)
        .join(Stock, Price.stock_id == Stock.id)
        .filter(Price.date >= start, Price.date <= end, Stock.ticker.in_(tickers))
    )
    df = pd.read_sql(q.statement, session.bind)
    panel = df.pivot(index="date", columns="ticker", values="close")
    panel = panel.sort_index()
    panel = panel.ffill().dropna(how="all")   # ensure we have at least one price per date
    return panel


def _rank_stocks(df_fund: pd.DataFrame, rankings: List[RankSpec]) -> pd.Series:
    """
    Composite rank: for each metric compute percentile (ascending or descending),
    then average across all metrics. Lower final rank = better.
    """
    ranks = []
    for spec in rankings:
        col = spec.metric
        if col not in df_fund.columns:
            raise ValueError(f"Metric {col} not present in fundamentals")
        series = df_fund[col]
        # percentile rank
        if spec.ascending:
            rank = series.rank(pct=True, method="average")
        else:
            rank = (1 - series.rank(pct=True, method="average"))
        ranks.append(rank)
    composite = pd.concat(ranks, axis=1).mean(axis=1)
    return composite.sort_values()   # best first


def _compute_weights(selected: pd.Index, df_fund: pd.DataFrame,
                     config: BacktestConfig) -> pd.Series:
    """Return a Series ticker -> weight (sums to 1)."""
    if config.weighting == Weighting.equal:
        return pd.Series(1 / len(selected), index=selected)

    elif config.weighting == Weighting.market_cap:
        caps = df_fund.loc[selected, "market_cap"]
        return caps / caps.sum()

    elif config.weighting == Weighting.metric:
        metric = config.metric_name
        values = df_fund.loc[selected, metric]
        # replace negative/NaN with zero to avoid nonsensical weights
        values = values.clip(lower=0).fillna(0)
        if values.sum() == 0:
            # fallback to equal
            return pd.Series(1 / len(selected), index=selected)
        return values / values.sum()
    else:
        raise ValueError("Unsupported weighting method")


def run_backtest(config: BacktestConfig) -> Dict[str, Any]:
    """
    Main public function – receives a Pydantic config, returns JSON‑serialisable dict.
    """
    session = SessionLocal()
    try:
        # -------------------------------------------------------
        # 1️⃣ Build rebalance calendar
        reb_dates = get_rebalance_dates(config.start_date, config.end_date, config.rebalance)

        # 2️⃣ Load price matrix for entire horizon (all stocks)
        # First, get list of all tickers (we will later subset)
        all_tickers = [t[0] for t in session.query(Stock.ticker).all()]
        price_panel = _load_prices(session, all_tickers, config.start_date, config.end_date)

        # 3️⃣ Initialise equity bookkeeping
        equity = config.initial_capital
        equity_curve = []
        drawdown_curve = []
        max_equity_seen = equity

        # store per‑rebalance portfolio snapshots
        portfolio_history = []

        # -------------------------------------------------------
        for i, reb_date in enumerate(reb_dates):
            # --- FUNDAMENTALS ---------------------------------
            fund_df = _load_fundamentals(session, reb_date, config.filters)

            # drop stocks without price data at rebalance date
            price_on_day = price_panel.loc[reb_date].dropna()
            fund_df = fund_df.loc[fund_df.index.intersection(price_on_day.index)]

            # --- RANKING ---------------------------------------
            ranked = _rank_stocks(fund_df, config.rankings)
            selected = ranked.head(config.portfolio_size).index

            # --- WEIGHTS ---------------------------------------
            weights = _compute_weights(selected, fund_df, config)

            # --- RECORD SNAPSHOT --------------------------------
            portfolio_history.append({
                "date": reb_date.isoformat(),
                "tickers": list(selected),
                "weights": weights.round(4).to_dict(),
            })

            # --- FORWARD RETURN UNTIL NEXT REBALANCE ------------
            if i + 1 < len(reb_dates):
                next_date = reb_dates[i + 1]
            else:
                next_date = config.end_date

            # price series for selected tickers between reb_date (inclusive) and next_date (exclusive)
            sub_prices = price_panel.loc[reb_date:next_date, selected]
            # compute simple total return for each ticker over the period
            period_ret = sub_prices.iloc[-1] / sub_prices.iloc[0] - 1
            # portfolio period return = sum(weight * ticker_return)
            portfolio_ret = (weights * period_ret).sum()

            # update equity
            equity *= (1 + portfolio_ret)

            # record daily equity line (linear interpolation between dates)
            # fill daily equity for chart purposes
            daily_dates = pd.date_range(start=reb_date, end=next_date, closed='left')
            daily_eq = equity * np.ones(len(daily_dates))
            equity_curve.extend(zip(daily_dates, daily_eq))

            # drawdown tracking
            max_equity_seen = max(max_equity_seen, equity)
            drawdown = (equity - max_equity_seen) / max_equity_seen
            drawdown_curve.extend(zip(daily_dates, np.full(len(daily_dates), drawdown)))

        # -------------------------------------------------------
        # PERFORMANCE METRICS
        equity_series = pd.Series(dict(equity_curve))
        total_days = (config.end_date - config.start_date).days
        years = total_days / 365.25
        cagr = (equity_series.iloc[-1] / config.initial_capital) ** (1 / years) - 1

        daily_returns = equity_series.pct_change().dropna()
        sharpe = daily_returns.mean() / daily_returns.std() * np.sqrt(252)  # 252 trading days

        max_dd = min(drawdown for _, drawdown in drawdown_curve)  # most negative

        # top winners / losers: calculate total return over whole horizon for stocks that ever entered the portfolio
        all_selected = set()
        for snap in portfolio_history:
            all_selected.update(snap["tickers"])
        final_prices = price_panel.loc[config.end_date, list(all_selected)]
        start_prices = price_panel.loc[config.start_date, list(all_selected)]

        total_returns = (final_prices / start_prices - 1).dropna()
        top_winners = total_returns.nlargest(5).to_dict()
        top_losers = total_returns.nsmallest(5).to_dict()

        # -------------------------------------------------------
        result = {
            "equity_curve": [{"date": d.isoformat(), "value": float(v)} for d, v in equity_curve],
            "drawdown_curve": [{"date": d.isoformat(), "dd": float(dd)} for d, dd in drawdown_curve],
            "metrics": {
                "cagr": round(cagr, 4),
                "sharpe": round(sharpe, 4),
                "max_drawdown": round(max_dd, 4),
            },
            "portfolio_history": portfolio_history,
            "top_winners": top_winners,
            "top_losers": top_losers,
        }
        return result
    finally:
        session.close()
