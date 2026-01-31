import psycopg2

def get_conn():
    return psycopg2.connect(
        dbname="1LABTihonov",
        user="postgres",
        password="123",
        host="localhost",
        port="5432"
    )


def execute_query(query, params=None, fetch=False):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(query, params)

    result = None
    if fetch:
        result = cur.fetchall()

    conn.commit()
    cur.close()
    conn.close()
    return result