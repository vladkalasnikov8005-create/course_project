from collections import Counter
import re
from typing import Any, Dict, List

def process_bank_search(data: list[dict], search: str) -> list[dict]:
    
    if not search:
        return data
    pattern = re.compile(re.escape(search), re.IGNORECASE)
    result = []
    for transaction in data:
        description = transaction.get("description")
        if isinstance(description, str) and pattern.search(description):
            result.append(transaction)
    return result

def process_bank_operations(data: list[dict], categories: list[str]) -> dict[str, int]:
    
    matched_categories = []
    for transaction in data:
        description = transaction.get("description")
        if not isinstance(description, str):
            continue
        for category in categories:
            if re.search(re.escape(category), description, re.IGNORECASE):
                matched_categories.append(category)
    counts = Counter(matched_categories)
    return {category: counts[category] for category in categories}

def filter_by_state(
    data: List[Dict[str, Any]], state: str = "EXECUTED"
) -> List[Dict[str, Any]]:
    
    filtered_data = [item for item in data if item.get("state") == state]
    return filtered_data

def sort_by_date(
    data: List[Dict[str, Any]], reverse: bool = True
) -> List[Dict[str, Any]]:
    
    sorted_data = sorted(
        data, key=lambda item: item.get("date", ""), reverse=reverse
    )
    return sorted_data