import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='123456',
    database='job_portal'
)
with conn.cursor() as cursor:
    # Applications table update
    try:
        cursor.execute("ALTER TABLE applications ADD COLUMN status VARCHAR(50) DEFAULT 'Pending'")
        print("Added status to applications table.")
    except Exception as e:
        print("applications error:", e)

    # Users table update
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN resume_link VARCHAR(255) DEFAULT ''")
        cursor.execute("ALTER TABLE users ADD COLUMN about_me TEXT")
        cursor.execute("ALTER TABLE users ADD COLUMN company_name VARCHAR(150) DEFAULT ''")
        print("Added profile fields to users table.")
    except Exception as e:
        print("users error:", e)

conn.commit()
conn.close()
