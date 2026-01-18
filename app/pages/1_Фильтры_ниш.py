# app/pages/1_Фильтры_ниш.py

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from app.db import get_conn


st.set_page_config(page_title="Фильтры ниш", layout="wide")
st.title("Фильтры ниш (MVP)")
st.caption("Источник: category_metrics_monthly. Отбор по порогам. Кнопка обновления месяцев сбрасывает кеш.")


if st.button("Обновить список месяцев"):
    st.cache_data.clear()


@st.cache_data(ttl=60)
def get_months() -> list[str]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("select distinct snapshot_month from category_metrics_monthly order by snapshot_month desc")
    months = [r[0].isoformat() for r in cur.fetchall()]
    cur.close()
    conn.close()
    return months


@st.cache_data(ttl=30)
def load_month(month: str) -> pd.DataFrame:
    conn = get_conn()
    q = """
    select
        snapshot_month,
        category_id,
        category_name,
        total_products,
        products_with_sales,
        products_with_sales_pct,
        products_with_stock,
        total_stock,
        sellers,
        sellers_with_sales,
        new_products,
        turnover_days,
        frozen_stock_units,
        frozen_stock_rub,
        frozen_stock_pct
    from category_metrics_monthly
    where snapshot_month = %s::date
    """
    df = pd.read_sql_query(q, conn, params=(month,))
    conn.close()
    return df


months = get_months()
if not months:
    st.error("В category_metrics_monthly нет данных. Импортируй CSV и запусти scripts.build_monthly.")
    st.stop()

month = st.selectbox("Месяц", months, index=0)

df = load_month(month)

st.subheader("Пороговые фильтры")

c1, c2, c3, c4 = st.columns(4)

with c1:
    min_products_sales = st.number_input("Мин. товары с продажами (шт.)", min_value=0, value=0, step=10)
    min_sales_pct = st.number_input("Мин. % товаров с продажами", min_value=0.0, max_value=100.0, value=0.0, step=1.0)

with c2:
    min_sellers_sales = st.number_input("Мин. продавцы с продажами (шт.)", min_value=0, value=0, step=5)
    min_total_products = st.number_input("Мин. товаров всего (шт.)", min_value=0, value=0, step=100)

with c3:
    min_sellers = st.number_input("Мин. продавцов всего (шт.)", min_value=0, value=0, step=10)
    max_frozen_pct = st.number_input("Макс. заморозка (%)", min_value=0.0, max_value=100.0, value=100.0, step=1.0)

with c4:
    max_turnover = st.number_input("Макс. оборачиваемость (дн.)", min_value=0.0, value=9999.0, step=10.0)
    min_new_products = st.number_input("Мин. новинок (шт.)", min_value=0, value=0, step=10)

filtered = df.copy()

if min_total_products > 0:
    filtered = filtered[filtered["total_products"].fillna(0) >= min_total_products]

if min_products_sales > 0:
    filtered = filtered[filtered["products_with_sales"].fillna(0) >= min_products_sales]

if min_sales_pct > 0:
    filtered = filtered[filtered["products_with_sales_pct"].fillna(0) >= min_sales_pct]

if min_sellers > 0:
    filtered = filtered[filtered["sellers"].fillna(0) >= min_sellers]

if min_sellers_sales > 0:
    filtered = filtered[filtered["sellers_with_sales"].fillna(0) >= min_sellers_sales]

if min_new_products > 0:
    filtered = filtered[filtered["new_products"].fillna(0) >= min_new_products]

if max_frozen_pct < 100:
    filtered = filtered[filtered["frozen_stock_pct"].fillna(0) <= max_frozen_pct]

if max_turnover < 9999:
    filtered = filtered[filtered["turnover_days"].fillna(0) <= max_turnover]

st.write(f"Строк в месяце: {len(df)} → после фильтров: {len(filtered)}")

st.subheader("Результаты")

sort_col = st.selectbox(
    "Сортировка",
    [
        "products_with_sales",
        "products_with_sales_pct",
        "sellers_with_sales",
        "total_products",
        "sellers",
        "frozen_stock_pct",
        "turnover_days",
        "new_products",
        "total_stock",
        "frozen_stock_rub",
    ],
    index=0,
)
ascending = st.checkbox("По возрастанию", value=False)

filtered = filtered.sort_values(sort_col, ascending=ascending)

st.dataframe(
    filtered[
        [
            "category_name",
            "total_products",
            "products_with_sales",
            "products_with_sales_pct",
            "sellers",
            "sellers_with_sales",
            "new_products",
            "turnover_days",
            "frozen_stock_pct",
            "frozen_stock_units",
            "frozen_stock_rub",
            "total_stock",
        ]
    ],
    width="stretch",
    height=650,
)
