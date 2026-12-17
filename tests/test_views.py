from src.views import main_view, greeting

def test_greeting():
    assert greeting(10) == "Доброе утро"
