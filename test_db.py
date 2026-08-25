import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

print("DB HOST :", os.getenv("DB_HOST"))
print("DB PORT :", os.getenv("DB_PORT"))
print("DB NAME :", os.getenv("DB_NAME"))
print("DB USER :", os.getenv("DB_USER"))

try:

    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=10,
        sslmode="disable"
    )

    print("\n✅ PostgreSQL connection successful!")

    cursor = conn.cursor()

    cursor.execute("SELECT version();")

    result = cursor.fetchone()

    print("\nPostgreSQL version:")
    print(result[0])

    cursor.close()
    conn.close()

except Exception as e:

    print("\n❌ PostgreSQL connection failed:")
    print(e)