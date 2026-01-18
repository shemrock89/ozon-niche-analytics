-- =========================
-- 001_schema.sql
-- Ozon Niche Analytics — MVP
-- =========================

-- 1. Импорты (метаданные загрузок CSV)
create table if not exists imports (
    id bigserial primary key,

    snapshot_month date not null,          -- месяц данных (задаётся вручную)
    version integer not null default 1,     -- версия импорта месяца (re-import)

    source_filename text not null,
    rows_count integer not null,

    imported_at timestamptz not null default now(),

    unique (snapshot_month, version)
);

-- 2. Raw-данные по категориям (как в CSV, без агрегации)
create table if not exists category_metrics_raw (
    id bigserial primary key,

    import_id bigint not null
        references imports(id)
        on delete cascade,

    snapshot_month date not null,

    category_id text not null,
    category_name text not null,

    -- базовые метрики (MVP)
    total_products integer,
    products_with_sales integer,
    products_with_sales_pct numeric(5,2),

    products_with_stock integer,
    total_stock integer,

    sellers integer,
    sellers_with_sales integer,

    new_products integer,

    turnover_days numeric(8,2),

    frozen_stock_units integer,
    frozen_stock_rub numeric(14,2),
    frozen_stock_pct numeric(5,2)
);

create index if not exists idx_raw_snapshot_month
    on category_metrics_raw (snapshot_month);

create index if not exists idx_raw_category
    on category_metrics_raw (category_id);

-- 3. Агрегированные месячные метрики по категории
-- (результат обработки raw-данных)
create table if not exists category_metrics_monthly (
    id bigserial primary key,

    snapshot_month date not null,
    category_id text not null,
    category_name text not null,

    total_products integer,
    products_with_sales integer,
    products_with_sales_pct numeric(5,2),

    products_with_stock integer,
    total_stock integer,

    sellers integer,
    sellers_with_sales integer,

    new_products integer,

    turnover_days numeric(8,2),

    frozen_stock_units integer,
    frozen_stock_rub numeric(14,2),
    frozen_stock_pct numeric(5,2),

    unique (snapshot_month, category_id)
);

create index if not exists idx_monthly_snapshot_month
    on category_metrics_monthly (snapshot_month);

-- 4. Проблемы валидации данных при импорте
create table if not exists validation_issues (
    id bigserial primary key,

    import_id bigint not null
        references imports(id)
        on delete cascade,

    row_number integer,          -- строка CSV (если применимо)
    column_name text,            -- имя колонки
    issue_type text not null,    -- например: invalid_percent, missing_column
    issue_message text not null,

    created_at timestamptz not null default now()
);
