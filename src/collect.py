# Код написан с помощью ИИ
import time
from datetime import datetime
from pathlib import Path
import requests
import pandas as pd

URL = "https://dummyjson.com/products"

def get_data(limit=50, skip=0):
    r = requests.get(URL, params={"limit": limit, "skip": skip}, timeout=30)
    r.raise_for_status()
    return r.json()

def collect():
    items = []
    skip = 0
    for i in range(4):
        data = get_data(50, skip)
        products = data["products"]
        if not products:
            break
        items.extend(products)
        skip += 50
        time.sleep(1)
    return items

def save(items):
    df = pd.json_normalize(items)
    folder = Path(__file__).parent.parent / "data" / "raw"
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    path = folder / f"products_{now}.csv"
    df.to_csv(path, index=False)
    print("Строк:", len(df))
    print("Файл:", path)

if __name__ == "__main__":
    data = collect()
    save(data)