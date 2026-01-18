import os
from urllib.parse import urlparse
from dotenv import load_dotenv
import psycopg2
from sqlalchemy import create_engine, text

load_dotenv()
u = os.getenv("DATABASE_URL")
if not u:
    raise SystemExit("DATABASE_URL is not set in .env")

p = urlparse(u)

def get_conn():
    return psycopg2.connect(
        dbname=p.path.lstrip("/"),
        user=p.username,
        password=p.password,
        host=p.hostname,
        port=p.port or 5432,
        sslmode="require",
        connect_timeout=10,
        application_name="ozon-niche-analytics",
    )

# ВАЖНО: используем "postgresql+psycopg2" и creator,
# чтобы SQLAlchemy не делал проблемную инициализацию сам.
engine = create_engine(
    "postgresql+psycopg2://",
    creator=get_conn,
    pool_pre_ping=True,
)

with engine.connect() as conn:
    v = conn.execute(text("select version()")).scalar_one()
    one = conn.execute(text("select 1")).scalar_one()
    print("OK:", v)
    print("select 1 ->", one)
