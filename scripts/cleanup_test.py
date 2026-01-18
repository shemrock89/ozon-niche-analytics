from app.db import get_conn

conn = get_conn()
cur = conn.cursor()
cur.execute("drop table if exists neon_bulk_test;")
conn.commit()
cur.close()
conn.close()
print("OK: dropped neon_bulk_test")
