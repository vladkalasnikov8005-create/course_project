
from __future__ import annotations

import pandas as pd
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
import pandas as pd

from src.utils import filter_by_period, load_transactions

logger = logging.getLogger(__name__)

def greeting(hour: int) -> str:
    if 6 <= hour < 12:
        return "Доброе утро"
    if 12 <= hour < 18:
        return "Добрый день"
    if 18 <= hour < 23:
        return "Добрый вечер"
    return "Доброй ночи"

def get_currency_rates(user_currencies: List[str]) -> List[Dict[str, Any]]:
    rates: List[Dict[str, Any]] = []
    fallback = {"USD": 73.21, "EUR": 87.08}
    try:
        resp = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
        resp.raise_for_status()
        data = resp.json()
        rub_rate = data.get("rates", {}).get("RUB")
        for curr in user_currencies:
            if curr == "USD":
                rates.append({"currency": curr, "rate": round(rub_rate, 2) if rub_rate else fallback[curr]})
            elif curr == "EUR" and rub_rate and "EUR" in data.get("rates", {}):
                eur_usd = data["rates"]["EUR"]
                rate = round(rub_rate / eur_usd, 2) if eur_usd else fallback[curr]
                rates.append({"currency": curr, "rate": rate})
            else:
                rates.append({"currency": curr, "rate": fallback.get(curr, 75.0)})
    except Exception as exc:
        logger.warning("Ошибка API курсов: %s", exc)
        for curr in user_currencies:
            rates.append({"currency": curr, "rate": fallback.get(curr, 75.0)})
    return rates

def get_stock_prices(user_stocks: List[str]) -> List[Dict[str, Any]]:
    prices: List[Dict[str, Any]] = []
    fallback = {
        "AAPL": 150.12, "AMZN": 3173.18, "GOOGL": 2742.39,
        "MSFT": 296.71, "TSLA": 1007.08,
    }
    try:
        for stock in user_stocks:
            url = f"https://query2.finance.yahoo.com/v8/finance/chart/{stock}?range=1d&interval=1d"
            resp = requests.get(url, timeout=5)
            resp.raise_for_status()
            data = resp.json()
            result = data.get("chart", {}).get("result", [{}])[0]
            meta = result.get("meta", {})
            price = meta.get("regularMarketPrice") or meta.get("previousClose")
            prices.append({"stock": stock, "price": float(price) if price else fallback.get(stock, 100.0)})
    except Exception as exc:
        logger.warning("Ошибка API акций: %s", exc)
        for stock in user_stocks:
            prices.append({"stock": stock, "price": fallback.get(stock, 100.0)})
    return prices

def main_view(date_str: str) -> Dict[str, Any]:
    
    dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    df = load_transactions()
    df = filter_by_period(df, date_str)

    greeting_text = greeting(dt.hour)

    cards = []
    if "Номер карты" in df.columns:
        cards_df = df[df["Номер карты"].notna()].copy()
        cards_df["last_digits"] = cards_df["Номер карты"].astype(str).str[-4:]
        expenses = cards_df[cards_df["Сумма операции"] < 0].copy()
        grouped = expenses.groupby("last_digits")["Сумма операции"].sum().abs()
        for digits, total in grouped.items():
            cards.append({
                "last_digits": str(digits),
                "total_spent": round(float(total), 2),
                "cashback": round(float(total) / 100, 2),
            })

    top_df = df.sort_values("Сумма операции", ascending=False).head(5)
    top_transactions = []
    for _, row in top_df.iterrows():
        top_transactions.append({
            "date": row["Дата операции"].strftime("%d.%m.%Y")
                if pd.notna(row["Дата операции"]) else "",
            "amount": float(row["Сумма операции"]),
            "category": str(row["Категория"]) if pd.notna(row.get("Категория")) else "",
            "description": str(row["Описание"]) if pd.notna(row.get("Описание")) else "",
        })

    try:
        settings_path = Path(__file__).resolve().parent.parent / "user_settings.json"
        with open(settings_path, "r", encoding="utf-8") as f:
            settings = json.load(f)
    except Exception:
        settings = {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]}

    currency_rates = get_currency_rates(settings.get("user_currencies", ["USD", "EUR"]))
    stock_prices = get_stock_prices(settings.get("user_stocks", ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]))

    return {
        "greeting": greeting_text,
        "cards": cards,
        "top_transactions": top_transactions,
        "currency_rates": currency_rates,
        "stock_prices": stock_prices,
    }