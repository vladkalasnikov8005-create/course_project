from src.reports import spending_by_category, spending_by_weekday, spending_by_workday, save_report
import pandas as pd

def test_spending_by_category_smoke():
    data = [{"Категория": "Супермаркеты", "Сумма операции": -500, "Дата операции": "2021-12-01"}]
    df = spending_by_category(data)
    assert "Сумма расходов" in df.columns

def test_spending_by_weekday_smoke():
    data = [{"Категория": "А", "Сумма операции": -100, "Дата операции": "2021-12-01"}]
    df = spending_by_weekday(data)
    assert len(df) == 7

def test_spending_by_workday_smoke():
    data = [{"Категория": "А", "Сумма операции": -100, "Дата операции": "2021-12-01"}]
    df = spending_by_workday(data)
    assert len(df) == 2

def test_decorator_writes_file():
    df = pd.DataFrame({"A": [1]})
    res = save_report("tests/test_report_out.xlsx")(lambda: df)()
    assert res is not None
