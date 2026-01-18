from app.db import get_conn

def main():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        select table_name
        from information_schema.tables
        where table_schema='public'
        order by table_name
    """)
    for (name,) in cur.fetchall():
        print(name)
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
