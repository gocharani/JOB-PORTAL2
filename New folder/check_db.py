import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='123456',
    database='job_portal'
)
with conn.cursor() as cursor:
    cursor.execute("SHOW TABLES")
    tables = [row[0] for row in cursor.fetchall()]
    for t in tables:
        print(f"--- Table: {t} ---")
        cursor.execute(f"DESCRIBE {t}")
        for row in cursor.fetchall():
            print(row)
conn.close()
