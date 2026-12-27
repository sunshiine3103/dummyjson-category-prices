"""Настройки проекта DummyJSON для Flask-шаблона (ДЗ 4).
Настройки выполнены с помощью ИИ (ChatGPT).
"""
import os

CSV_PATH = os.getenv("DATA_FILE", "data/products.csv")

X_COLUMN = "category"
Y_COLUMN = "price"
FILTER_COLUMN = "price_group"

FILTER_OPTIONS = {
    "all": "Все группы",
    "low": "До $50",
    "mid": "$50–500",
    "high": "От $500",
}

DEFAULT_FILTER = "all"

CHART_TYPE = "bar"
AGGREGATION = "mean"
X_IS_DATE = False

PAGE_TITLE = "DummyJSON: средняя цена по категориям"
PAGE_SUBTITLE = "Каталог DummyJSON, снимок 20.12.2026 · 194 товара"
FILTER_LABEL = "Выберите ценовую группу"
X_LABEL = "Категория товара"
Y_LABEL = "Средняя цена, USD"
SOURCE_NOTE = "Данные: DummyJSON API (https://dummyjson.com/products), учебный снимок от 20.12.2026"
