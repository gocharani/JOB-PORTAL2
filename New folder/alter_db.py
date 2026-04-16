import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='123456',
    database='job_portal'
)
with conn.cursor() as cursor:
    # Add employer_id and posted_at to jobs
    try:
        cursor.execute("ALTER TABLE jobs ADD COLUMN employer_id INT DEFAULT 0")
        cursor.execute("ALTER TABLE jobs ADD COLUMN posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        print("Added columns to jobs table.")
    except Exception as e:
        print("jobs error:", e)

    # Add applied_at to applications
    try:
        cursor.execute("ALTER TABLE applications ADD COLUMN applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        print("Added columns to applications table.")
    except Exception as e:
        print("applications error:", e)

conn.commit()
conn.close()
