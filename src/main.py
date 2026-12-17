import json
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.chdir(BASE_DIR)  # чтобы data/operations.xlsx и user_settings.json находились из любой папки запуска

from src.views import main_view

def main():
    print("1 — JSON  2 — CSV  3 — Excel  0 — выход")
    choice = input("Выбор: ").strip()
    if choice == "0":
        return
    path = input("Путь к файлу (например data/operations.xlsx): ").strip()
    if choice == "1":
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            result = main_view("2021-12-20 10:00:00")
            print(result)
        except Exception:
            result = main_view("2021-12-20 10:00:00")
            print(result)
    else:
        print("Заглушка: используйте JSON или подготовьте df в utils")

if __name__ == "__main__":
    main()