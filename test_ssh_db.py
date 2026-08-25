from database import get_connection


try:

    print("=" * 60)
    print("SSH + PostgreSQL CONNECTION TEST")
    print("=" * 60)

    db = get_connection()

    connection = db.connect()

    cursor = connection.cursor()

    cursor.execute(
        "SELECT version();"
    )

    result = cursor.fetchone()

    print("\nSUCCESS!")
    print("\nPostgreSQL version:")
    print(result[0])

    cursor.execute(
        "SELECT current_database();"
    )

    result = cursor.fetchone()

    print(
        "\nDatabase:",
        result[0]
    )

    cursor.execute(
        "SELECT current_user;"
    )

    result = cursor.fetchone()

    print(
        "User:",
        result[0]
    )

    cursor.close()

    db.close()

    print("\n" + "=" * 60)
    print("CONNECTION TEST PASSED")
    print("=" * 60)


except Exception as e:

    print("\n" + "=" * 60)
    print("CONNECTION TEST FAILED")
    print("=" * 60)

    print(type(e).__name__)
    print(e)