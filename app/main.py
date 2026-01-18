# app/main.py

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import io
import re
import traceback

import pandas as pd
import streamlit as st

from app.db import get_conn


st.set_page_config(page_title="Ozon Niche Analytics", layout="wide")
st.title("Ozon Niche Analytics — MVP")
st.caption("Этап 0.2: Preview CSV + импорт месяца в БД (imports → category_metrics_raw) через COPY")


uploaded = st.file_uploader("Загрузи CSV (1 файл = 1 месяц)", type=["csv"])

col1, col2, col3, col4 = st.columns(4)
with col1:
    delimiter = st.selectbox("Разделитель", [",", ";", "\t"], index=1)
with col2:
    encoding = st.selectbox("Кодировка", ["utf-8", "utf-8-sig", "cp1251"], index=1)
with col3:
    snapshot_month = st.text_input("Месяц (YYYY-MM-01)", "2025-12-01")
with col4:
    version = st.number_input("Версия", min_value=1, value=1, step=1)

REQUIRED_COLUMNS = [
    "Название предмета",
    "Товары, шт.",
    "Товары с продажами, шт.",
    "% товаров с продажами",
    "Товары с остатками, шт.",
    "Суммарные остатки, шт.",
    "Продавцы",
    "Продавцы с продажами",
    "Количество новинок",
    "Оборачиваемость, дн.",
    "Замороженный остаток, шт.",
    "Замороженный остаток в цене, ₽",
    "Замороженный остаток, %",
]


def parse_month(value: str) -> bool:
    return bool(re.fullmatch(r"\d{4}-\d{2}-01", (value or "").strip()))


def to_num(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    s = s.str.replace("\u00a0", "", regex=False)
    s = s.str.replace(" ", "", regex=False)
    s = s.str.replace("₽", "", regex=False)
    s = s.str.replace("%", "", regex=False)
    s = s.str.replace(",", ".", regex=False)
    s = s.replace({"": None, "nan": None, "None": None})
    return pd.to_numeric(s, errors="coerce")


def import_to_db(df: pd.DataFrame, month: str, ver: int, filename: str):
    # 1) создаём запись imports
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            insert into imports (snapshot_month, version, source_filename, rows_count)
            values (%s, %s, %s, %s)
            returning id
            """,
            (month, ver, filename, int(len(df))),
        )
        import_id = cur.fetchone()[0]
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

    # 2) готовим плоскую таблицу для COPY (преобразования 1 раз)
    cat_name = df["Название предмета"].astype(str).str.strip()

    out = pd.DataFrame({
        "import_id": import_id,
        "snapshot_month": month,
        "category_id": cat_name,      # временно: id=name
        "category_name": cat_name,

        "total_products": to_num(df["Товары, шт."]),
        "products_with_sales": to_num(df["Товары с продажами, шт."]),
        "products_with_sales_pct": to_num(df["% товаров с продажами"]),

        "products_with_stock": to_num(df["Товары с остатками, шт."]),
        "total_stock": to_num(df["Суммарные остатки, шт."]),

        "sellers": to_num(df["Продавцы"]),
        "sellers_with_sales": to_num(df["Продавцы с продажами"]),

        "new_products": to_num(df["Количество новинок"]),
        "turnover_days": to_num(df["Оборачиваемость, дн."]),

        "frozen_stock_units": to_num(df["Замороженный остаток, шт."]),
        "frozen_stock_rub": to_num(df["Замороженный остаток в цене, ₽"]),
        "frozen_stock_pct": to_num(df["Замороженный остаток, %"]),
    })

    buf = io.StringIO()
    out.to_csv(
        buf,
        sep="\t",
        index=False,
        header=False,
        na_rep="\\N",
        lineterminator="\n",
    )
    buf.seek(0)

    # 3) COPY в category_metrics_raw
    conn2 = get_conn()
    cur2 = conn2.cursor()
    try:
        cur2.copy_expert(
            """
            copy category_metrics_raw (
                import_id,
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
            )
            from stdin with (format csv, delimiter E'\\t', null '\\N')
            """,
            buf,
        )
        conn2.commit()
        return import_id, len(out)
    except Exception:
        conn2.rollback()
        # best-effort cleanup: удаляем запись imports (если схема с cascade)
        try:
            cur2.execute("delete from imports where id=%s", (import_id,))
            conn2.commit()
        except Exception:
            pass
        raise
    finally:
        cur2.close()
        conn2.close()


if uploaded:
    if not parse_month(snapshot_month):
        st.error("Месяц должен быть в формате YYYY-MM-01")
        st.stop()

    try:
        df = pd.read_csv(io.BytesIO(uploaded.getvalue()), sep=delimiter, encoding=encoding)
    except Exception as e:
        st.error(f"Не удалось прочитать CSV: {e}")
        st.stop()

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        st.error("Не хватает колонок:")
        st.write(missing)
        st.stop()

    st.subheader("Preview")
    st.dataframe(df.head(20), width="stretch")
    st.write(f"Строк: {len(df)} | Колонок: {df.shape[1]}")

    if st.button("Импортировать месяц", type="primary"):
        with st.spinner("Импортирую в БД (COPY)..."):
            try:
                import_id, rows = import_to_db(df, snapshot_month, int(version), uploaded.name)
                st.success(f"OK: import_id={import_id}, строк загружено={rows}")
            except Exception as e:
                st.error(f"Ошибка импорта: {e}")
                st.code(traceback.format_exc())
                st.info("Если ошибка про уникальность (snapshot_month, version) — увеличь 'Версия' на +1.")
else:
    st.info("Загрузи CSV для начала")
