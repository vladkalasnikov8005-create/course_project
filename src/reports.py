
from functools import wraps
from pathlib import Path

import pandas as pd

def save_report(file_path="reports/report_default.xlsx"):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            if isinstance(result, pd.DataFrame):
                Path(file_path).parent.mkdir(parents=True, exist_ok=True)
                result.to_excel(file_path, index=False)
            return result
        return wrapper
    return decorator


def _transactions_frame(transactions: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(transactions)
    if df.empty:
        return df
    if "Категория" not in df and "category" in df:
        df["Категория"] = df["category"]
    if "Категория" not in df and "description" in df:
        df["Категория"] = df["description"]
    amount_column = next((name for name in ("Сумма платежа", "Сумма операции", "amount") if name in df), None)
    if amount_column is None:
        raise ValueError("В данных отсутствует столбец с суммой")
    df["_amount"] = pd.to_numeric(df[amount_column], errors="coerce").fillna(0)
    return df

@save_report("reports/spending_by_category.xlsx")
def spending_by_category(transactions: list[dict], category: str | None = None) -> pd.DataFrame:
    
    columns = ["Категория", "Сумма расходов"]
    df = _transactions_frame(transactions)
    if df.empty:
        return pd.DataFrame(columns=columns)
    if "Категория" not in df:
        raise ValueError("В данных отсутствует столбец категории или описания")
    source_amount = next(name for name in ("Сумма платежа", "Сумма операции", "amount") if name in df)
    if source_amount == "amount":
        df = df[df["_amount"] > 0].copy()
    else:
        df = df[df["_amount"] < 0].copy()
    df["Сумма расходов"] = df["_amount"].abs()
    if category:
        df = df[df["Категория"].astype(str).str.casefold() == category.casefold()]
    report = df.groupby("Категория", dropna=False)["Сумма расходов"].sum().reset_index()
    report["Сумма расходов"] = report["Сумма расходов"].round(2)
    return report.sort_values("Сумма расходов", ascending=False).reset_index(drop=True)

@save_report("reports/spending_by_weekday.xlsx")
def spending_by_weekday(transactions: list[dict]) -> pd.DataFrame:
    
    df = _transactions_frame(transactions)
    columns = ["День недели", "Сумма расходов"]
    if df.empty:
        return pd.DataFrame(columns=columns)
    date_column = "Дата операции" if "Дата операции" in df else "date"
    if date_column not in df:
        raise ValueError("В данных отсутствует дата операции")
    source_amount = next(name for name in ("Сумма платежа", "Сумма операции", "amount") if name in df)
    df["_date"] = pd.to_datetime(df[date_column], errors="coerce", dayfirst=True)
    df = df.dropna(subset=["_date"])
    df = df[df["_amount"] < 0] if source_amount != "amount" else df[df["_amount"] > 0]
    df["День недели"] = df["_date"].dt.day_name()
    df["Сумма расходов"] = df["_amount"].abs()
    return df.groupby("День недели")["Сумма расходов"].sum().reindex(
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], fill_value=0
    ).rename_axis("День недели").reset_index()

@save_report("reports/spending_by_workday.xlsx")
def spending_by_workday(transactions: list[dict]) -> pd.DataFrame:
    
    df = _transactions_frame(transactions)
    columns = ["Тип дня", "Сумма расходов"]
    if df.empty:
        return pd.DataFrame(columns=columns)
    date_column = "Дата операции" if "Дата операции" in df else "date"
    if date_column not in df:
        raise ValueError("В данных отсутствует дата операции")
    source_amount = next(name for name in ("Сумма платежа", "Сумма операции", "amount") if name in df)
    df["_date"] = pd.to_datetime(df[date_column], errors="coerce", dayfirst=True)
    df = df.dropna(subset=["_date"])
    df = df[df["_amount"] < 0] if source_amount != "amount" else df[df["_amount"] > 0]
    df["Тип дня"] = df["_date"].dt.dayofweek.map(lambda day: "Выходной" if day >= 5 else "Рабочий")
    df["Сумма расходов"] = df["_amount"].abs()
    return df.groupby("Тип дня")["Сумма расходов"].sum().reindex(["Рабочий", "Выходной"], fill_value=0).rename_axis("Тип дня").reset_index()

def save_report_to_excel(report: pd.DataFrame, file_path: str = "reports/spending_by_category.xlsx") -> None:
    
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    report.to_excel(path, index=False)