from app.db import get_conn

SCHEMA_SQL = """
create table if not exists imports (
    id bigserial primary key,
    snapshot_month date not null,
    version int not null,
    source_filename text not null,
    rows_count int not null,
    created_at timestamptz not null default now(),
    unique (snapshot_month, version)
);

create table if not exists category_metrics_raw (
    id bigserial primary key,
    import_id bigint not null references imports(id) on delete cascade,
    snapshot_month date not null,
    category_id text not null,
    category_name text not null,

    total_products int,
    products_with_sales int,
    products_with_sales_pct numeric(6,2),

    products_with_stock int,
    total_stock int,

    sellers int,
    sellers_with_sales int,

    new_products int,
    turnover_days numeric(10,2),

    frozen_stock_units int,
    frozen_stock_rub numeric(18,2),
    frozen_stock_pct numeric(6,2)
);

create index if not exists ix_category_metrics_raw_month on category_metrics_raw(snapshot_month);
create index if not exists ix_category_metrics_raw_import_id on category_metrics_raw(import_id);

create table if not exists category_metrics_monthly (
    id bigserial primary key,
    snapshot_month date not null,
    category_id text not null,
    category_name text not null,

    total_products int,
    products_with_sales int,
    products_with_sales_pct numeric(6,2),

    products_with_stock int,
    total_stock int,

    sellers int,
    sellers_with_sales int,

    new_products int,
    turnover_days numeric(10,2),

    frozen_stock_units int,
    frozen_stock_rub numeric(18,2),
    frozen_stock_pct numeric(6,2),

    created_at timestamptz not null default now(),
    unique (snapshot_month, category_id)
);

create table if not exists validation_issues (
    id bigserial primary key,
    import_id bigint references imports(id) on delete cascade,
    snapshot_month date,
    issue_type text not null,
    message text not null,
    context jsonb,
    created_at timestamptz not null default now()
);
"""

def main():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(SCHEMA_SQL)
    conn.commit()
    cur.close()
    conn.close()
    print("OK: schema applied")

if __name__ == "__main__":
    main()
