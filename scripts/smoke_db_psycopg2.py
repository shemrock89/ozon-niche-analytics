from app.db import get_conn

def main():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("select version()")
    print("OK:", cur.fetchone()[0])
    cur.execute("select current_schema()")
    print("schema:", cur.fetchone()[0])
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
