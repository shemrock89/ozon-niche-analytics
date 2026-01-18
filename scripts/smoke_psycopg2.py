import os
from urllib.parse import urlparse
from dotenv import load_dotenv
import psycopg2

load_dotenv()
u = os.getenv("DATABASE_URL")
if not u:
    raise SystemExit("DATABASE_URL is not set")

p = urlparse(u)

print("HOST:", p.hostname)
print("PORT:", p.port or 5432)
print("DB:", p.path.lstrip("/"))
print("USER:", p.username)

conn = psycopg2.connect(
    dbname=p.path.lstrip("/"),
    user=p.username,
    password=p.password,
    host=p.hostname,
    port=p.port or 5432,
    sslmode="require",
    connect_timeout=10,
    application_name="ozon-niche-analytics-smoke",
)
cur = conn.cursor()
cur.execute("select version()")
print("OK:", cur.fetchone()[0])
cur.close()
conn.close()
