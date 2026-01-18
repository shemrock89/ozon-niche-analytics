from app.db import get_conn

SQL = """
insert into category_metrics_monthly (
    snapshot_month, category_id, category_name,
    total_products, products_with_sales, products_with_sales_pct,
    products_with_stock, total_stock,
    sellers, sellers_with_sales,
    new_products, turnover_days,
    frozen_stock_units, frozen_stock_rub, frozen_stock_pct
)
select
    snapshot_month, category_id, max(category_name) as category_name,
    max(total_products) as total_products,
    max(products_with_sales) as products_with_sales,
    max(products_with_sales_pct) as products_with_sales_pct,
    max(products_with_stock) as products_with_stock,
    max(total_stock) as total_stock,
    max(sellers) as sellers,
    max(sellers_with_sales) as sellers_with_sales,
    max(new_products) as new_products,
    max(turnover_days) as turnover_days,
    max(frozen_stock_units) as frozen_stock_units,
    max(frozen_stock_rub) as frozen_stock_rub,
    max(frozen_stock_pct) as frozen_stock_pct
from category_metrics_raw
group by snapshot_month, category_id
on conflict (snapshot_month, category_id) do update set
    category_name = excluded.category_name,
    total_products = excluded.total_products,
    products_with_sales = excluded.products_with_sales,
    products_with_sales_pct = excluded.products_with_sales_pct,
    products_with_stock = excluded.products_with_stock,
    total_stock = excluded.total_stock,
    sellers = excluded.sellers,
    sellers_with_sales = excluded.sellers_with_sales,
    new_products = excluded.new_products,
    turnover_days = excluded.turnover_days,
    frozen_stock_units = excluded.frozen_stock_units,
    frozen_stock_rub = excluded.frozen_stock_rub,
    frozen_stock_pct = excluded.frozen_stock_pct
;
"""

def main():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(SQL)
    conn.commit()

    cur.execute("select count(*) from category_metrics_monthly")
    print("monthly:", cur.fetchone()[0])

    cur.close()
    conn.close()
    print("OK: build_monthly done")

if __name__ == "__main__":
    main()
