from src.services import simple_search, investment_bank

def test_simple_search_empty():
    assert simple_search("", []) == "[]"

def test_investment_bank_positive():
    assert investment_bank("2021-12", [{"Дата операции":"2021-12-01","Сумма операции":1712}], 50) == 38.0
