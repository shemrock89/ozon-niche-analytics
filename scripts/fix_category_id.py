from app.db import get_conn

def main():
    conn = get_conn()
    cur = conn.cursor()

    # Проставим category_id как md5 от имени (стабильно)
    cur.execute("""
        update category_metrics_raw
        set category_id = md5(category_name)
        where category_id = category_name or category_id is null
    """)
    cur.execute("""
        update category_metrics_monthly
        set category_id = md5(category_name)
        where category_id = category_name or category_id is null
    """)

    conn.commit()

    cur.execute("select count(*) from category_metrics_monthly where category_id = category_name")
    left = cur.fetchone()[0]
    cur.close()
    conn.close()

    print("OK: category_id updated, remaining name-based:", left)

if __name__ == "__main__":
    main()
