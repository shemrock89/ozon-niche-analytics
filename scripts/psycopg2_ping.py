import os
from pathlib import Path
from dotenv import load_dotenv
import psycopg2

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

dsn = os.environ["DATABASE_URL"]

conn = psycopg2.connect(dsn, connect_timeout=10)
cur = conn.cursor()
cur.execute("select 1;")
print(cur.fetchone())
cur.close()
conn.close()
print("OK")
