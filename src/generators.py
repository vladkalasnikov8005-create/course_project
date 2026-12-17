from typing import Any, Dict, Iterator, List

def filter_by_currency(
    transactions: List[Dict[str, Any]], currency: str
) -> Iterator[Dict[str, Any]]:
    
    for transaction in transactions:
        op_amount = transaction.get("operationAmount")
        if isinstance(op_amount, dict):
            code = op_amount.get("currency", {}).get("code")
        else:
            code = transaction.get("currency_code")

        if code == currency:
            yield transaction

def transaction_descriptions(transactions: List[Dict[str, Any]]) -> Iterator[str]:
    
    for transaction in transactions:
        yield transaction.get("description", "")

def card_number_generator(start: int, end: int) -> Iterator[str]:
    
    for number in range(start, end + 1):
        num_str = f"{number:016d}"
        yield f"{num_str[:4]} {num_str[4:8]} {num_str[8:12]} {num_str[12:]}"