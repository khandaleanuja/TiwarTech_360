import os
import pymysql


def query(sql, params=()):
    """Run one statement. SELECT returns a list of dicts, INSERT returns the new id."""
    conn = pymysql.connect(
        host=os.environ["DB_HOST"], user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"], database=os.environ["DB_NAME"],
        cursorclass=pymysql.cursors.DictCursor, autocommit=True,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return list(cur.fetchall()) if cur.description else cur.lastrowid
    finally:
        conn.close()
