# backend/app/schemas.py
# ------------------------------------------------------------
# Pydantic models – the JSON contract between UI and API
# ------------------------------------------------------------
from datetime import date
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, validator


# ---------- Enums -------------------------------------------------
class Frequency(str, Enum):
    daily = "daily"
    monthly = "monthly"
    quarterly = "quarterly"
    yearly = "yearly"


class Weighting(str, Enum):
    equal = "equal"
    market_cap = "market_cap"
    metric = "metric"


# ---------- Helper sub‑models ------------------------------------
class FilterSpec(BaseModel):
    """Optional numeric filters that the user can set."""
    market_cap_min: Optional[float] = None   # in crore INR
    market_cap_max: Optional[float] = None
    roce_min: Optional[float] = None
    pat_min: Optional[float] = None


class RankSpec(BaseModel):
    """One ranking rule – metric name + direction."""
    metric: str                # e.g. "roce", "roe", "pe", "pb"
    ascending: bool = False   # False => descending (higher is better)


# ---------- Main request model ------------------------------------
class BacktestConfig(BaseModel):
    """
    JSON payload that the UI sends to POST /api/run.
    All fields are validated automatically by Pydantic.
    """
    start_date: date
    end_date: date
    rebalance: Frequency = Frequency.monthly
    portfolio_size: int = Field(20, ge=1)

    # optional numeric filters – if a field is None it is ignored
    filters: FilterSpec = Field(default_factory=FilterSpec)

    # at least one ranking rule must be supplied
    rankings: List[RankSpec] = Field(..., min_items=1)

    weighting: Weighting = Weighting.equal
    metric_name: Optional[str] = None   # required only when weighting == metric

    initial_capital: float = Field(1_000_000, gt=0)

    # -------------------------------------------------------------
    # Validation – enforce that metric_name is given when needed
    # -------------------------------------------------------------
    @validator("metric_name")
    def metric_needed_for_metric_weighting(cls, v, values):
        if values.get("weighting") == Weighting.metric and not v:
            raise ValueError("metric_name is required when weighting='metric'")
        return v
