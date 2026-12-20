# Код подготовлен с помощью ИИ (ChatGPT)
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

FIELDS = ["id", "title", "price", "category", "rating", "stock"]


def find_latest_raw():
    files = sorted(RAW_DIR.glob("products_*.csv"))
    if not files:
        raise FileNotFoundError("В data/raw нет файла products_*.csv")
    return files[-1]


def load_raw(path):
    return pd.read_csv(path)


def prepare_types(df):
    df = df[FIELDS].copy()
    df["id"] = df["id"].astype("int64")
    df["title"] = df["title"].astype("string")
    df["price"] = df["price"].astype("float64")
    df["category"] = df["category"].astype("string")
    df["rating"] = df["rating"].astype("float64")
    df["stock"] = df["stock"].astype("int64")
    return df


def clean_data(df):
    journal = []

    before = len(df)
    df = df.drop_duplicates()
    journal.append({
        "Поле": "Все поля",
        "Правило": "Удаление полных дубликатов",
        "Почему подходит": "Одна строка = один товар, полная копия не нужна",
        "Строк до": before,
        "Строк после": len(df),
        "Что могли потерять": "Ничего, если дубликаты были полными копиями",
    })

    before = len(df)
    df = df.drop_duplicates(subset=["id"], keep="first")
    journal.append({
        "Поле": "id",
        "Правило": "Удаление повторов бизнес-ключа id",
        "Почему подходит": "id товара в API должен быть уникальным",
        "Строк до": before,
        "Строк после": len(df),
        "Что могли потерять": "Конфликтующие версии одного id, если бы они были",
    })

    before = len(df)
    critical = ["id", "title", "price", "category", "rating", "stock"]
    df = df.dropna(subset=critical)
    journal.append({
        "Поле": "id, title, price, category, rating, stock",
        "Правило": "Удаление строк с пропусками в критических полях",
        "Почему подходит": "Без этих полей нельзя ответить на вопрос о средних ценах по категориям",
        "Строк до": before,
        "Строк после": len(df),
        "Что могли потерять": "Товары без обязательных атрибутов",
    })

    before = len(df)
    df = df[df["price"] > 0]
    journal.append({
        "Поле": "price",
        "Правило": "Оставить price > 0",
        "Почему подходит": "Цена товара должна быть положительной",
        "Строк до": before,
        "Строк после": len(df),
        "Что могли потерять": "Некорректные нулевые или отрицательные цены",
    })

    before = len(df)
    df = df[df["rating"].between(0, 5)]
    journal.append({
        "Поле": "rating",
        "Правило": "Оставить rating в диапазоне 0..5",
        "Почему подходит": "Рейтинг в API задаётся по шкале от 0 до 5",
        "Строк до": before,
        "Строк после": len(df),
        "Что могли потерять": "Некорректные значения рейтинга вне шкалы",
    })

    before = len(df)
    df = df[df["stock"] >= 0]
    journal.append({
        "Поле": "stock",
        "Правило": "Оставить stock >= 0",
        "Почему подходит": "Остаток товара не может быть отрицательным",
        "Строк до": before,
        "Строк после": len(df),
        "Что могли потерять": "Некорректные отрицательные остатки",
    })

    df["stock_value"] = (df["price"] * df["stock"]).round(2)
    journal.append({
        "Поле": "stock_value",
        "Правило": "Добавлен признак price * stock",
        "Почему подходит": "Условная стоимость остатка на складе",
        "Строк до": len(df),
        "Строк после": len(df),
        "Что могли потерять": "Ничего, строки не удаляются",
    })

    df = df.reset_index(drop=True)
    return df, pd.DataFrame(journal)


def run_asserts(df, raw_count):
    assert len(df) > 0, "Результат пуст"
    assert df["id"].notna().all() and df["id"].is_unique, "id не уникален или пуст"
    assert df[["title", "price", "category", "rating", "stock"]].notna().all().all(), "Пропуски в критических полях"
    assert (df["price"] > 0).all(), "Есть цена <= 0"
    assert df["rating"].between(0, 5).all(), "Рейтинг вне 0..5"
    assert (df["stock"] >= 0).all(), "Отрицательный stock"
    assert len(df) >= raw_count * 0.9, "Удалено более 10% строк"
    print("Assert пройдены. Строк:", len(df))


def save_processed(df, journal):
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    clean_path = PROCESSED_DIR / "clean.csv"
    journal_path = PROCESSED_DIR / "cleaning_journal.csv"
    df.to_csv(clean_path, index=False, encoding="utf-8")
    journal.to_csv(journal_path, index=False, encoding="utf-8")
    print("Сохранено:", clean_path)
    print("Сохранено:", journal_path)


def main():
    raw_path = find_latest_raw()
    print("Входной файл:", raw_path)
    raw_df = load_raw(raw_path)
    raw_count = len(raw_df)

    df = prepare_types(raw_df)
    df, journal = clean_data(df)
    run_asserts(df, raw_count)
    save_processed(df, journal)


if __name__ == "__main__":
    main()