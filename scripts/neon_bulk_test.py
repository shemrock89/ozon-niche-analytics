from app.db import get_conn

print("Connecting...")
conn = get_conn()
cur = conn.cursor()

print("Creating test table...")
cur.execute("""
create table if not exists neon_bulk_test (
    x int
)
""")
conn.commit()

print("Inserting 5000 rows...")
for i in range(1, 5001):
    cur.execute("insert into neon_bulk_test(x) values (%s)", (i,))
    if i % 500 == 0:
        conn.commit()
        print(f"committed {i}")

conn.commit()

cur.execute("select count(*) from neon_bulk_test")
print("Rows in table:", cur.fetchone()[0])

cur.close()
conn.close()
print("DONE OK")
