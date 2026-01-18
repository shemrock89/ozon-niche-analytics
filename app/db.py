# app/db.py

import os
from urllib.parse import urlparse

import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_conn():
    u = os.getenv("DATABASE_URL")
    if not u:
        raise RuntimeError("DATABASE_URL is not set in .env")

    p = urlparse(u)

    return psycopg2.connect(
        dbname=p.path.lstrip("/"),
        user=p.username,
        password=p.password,
        host=p.hostname,
        port=p.port or 5432,
        sslmode="require",
        connect_timeout=10,
        application_name="ozon-niche-analytics",
        options="-c statement_timeout=600000",  # 10 minutes
        keepalives=1,
        keepalives_idle=30,
        keepalives_interval=10,
        keepalives_count=5,
    )
