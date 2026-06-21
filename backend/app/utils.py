import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Tuple, Dict
from sqlalchemy.orm import Session
from .models import Stock, Price, Fundamental
from .schemas import BacktestConfig, Frequency, Weighting


def get_rebalance_dates(start: datetime, end: datetime, freq: Frequency) -> List[datetime]:
    """Return list of dates on which rebalancing occurs (inclusive)."""
    dates = []
    cur = start
    while cur <= end:
        dates.append(cur)
        if freq == Frequency.daily:
            cur += timedelta(days=1)
        elif freq == Frequency.monthly:
            cur = (cur.replace(day=1) + pd.DateOffset(months=1)).to_pydatetime()
        elif freq == Frequency.quarterly:
            cur = (cur.replace(day=1) + pd.DateOffset(months=3)).to_pydatetime()
        elif freq == Frequency.yearly:
            cur = (cur.replace(day=1) + pd.DateOffset(years=1)).to_pydatetime()
    return dates
