
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

def load_transactions(filepath: str = "data/operations.xlsx") -> pd.DataFrame:
    
    path = Path(filepath)
    if not path.is_absolute() and not path.exists() and (BASE_DIR / path).exists():
        path = BASE_DIR / path
    df = pd.read_excel(path, engine="openpyxl")
    if "Дата операции" in df.columns:
        df["Дата операции"] = pd.to_datetime(
            df["Дата операции"], dayfirst=True, errors="coerce"
        )
    return df

def filter_by_period(df: pd.DataFrame, date_str: str) -> pd.DataFrame:
    
    dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    start = dt.replace(day=1, hour=0, minute=0, second=0)
    end = dt
    mask = (df["Дата операции"] >= start) & (df["Дата операции"] <= end)
    return df.loc[mask].copy()