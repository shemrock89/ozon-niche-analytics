import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from app.db import get_conn


st.set_page_config(page_title="Динамика категории", layout="wide")
st.title("Динамика категории")
st.caption("История метрик по месяцам (category_metrics_monthly)")


@st.cache_data(ttl=60)
def load_categories() -> pd.DataFrame:
    conn = get_conn()
    df = pd.read_sql_query(
        """
        select category_id, category_name, count(*) as months
        from category_metrics_monthly
        group by category_id, category_name
        order by months desc, category_name
        """,
        conn,
    )
    conn.close()
    return df


@st.cache_data(ttl=30)
def load_series(category_id: str) -> pd.DataFrame:
    conn = get_conn()
    df = pd.read_sql_query(
        """
        select
            snapshot_month,
            category_name,
            total_products,
            products_with_sales,
            products_with_sales_pct,
            sellers,
            sellers_with_sales,
            new_products,
            turnover_days,
            frozen_stock_pct,
            frozen_stock_units,
            frozen_stock_rub,
            total_stock
        from category_metrics_monthly
        where category_id = %s
        order by snapshot_month
        """,
        conn,
        params=(category_id,),
    )
    conn.close()
    return df


cats = load_categories()
if cats.empty:
    st.error("Нет данных в category_metrics_monthly")
    st.stop()

query = st.text_input("Поиск по названию", "")
view = cats
if query.strip():
    view = view[view["category_name"].str.contains(query.strip(), case=False, na=False)]

st.write(f"Категорий: {len(view)} (из {len(cats)})")

# выбор категории
options = (view["category_name"] + "  —  " + view["months"].astype(str) + " мес.").tolist()
idx = 0
choice = st.selectbox("Категория", options, index=0 if options else 0)
cat_name = choice.split("  —  ")[0]
cat_id = view.loc[view["category_name"] == cat_name, "category_id"].iloc[0]

df = load_series(cat_id)

st.subheader("Таблица по месяцам")
st.dataframe(df, width="stretch", height=300)

st.subheader("Графики")
st.line_chart(df.set_index("snapshot_month")[["products_with_sales"]], height=220)
st.line_chart(df.set_index("snapshot_month")[["sellers_with_sales"]], height=220)
st.line_chart(df.set_index("snapshot_month")[["frozen_stock_pct"]], height=220)
st.line_chart(df.set_index("snapshot_month")[["turnover_days"]], height=220)
