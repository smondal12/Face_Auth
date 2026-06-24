import mysql.connector

try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sapt@24190",
        database="face_auth_bank"
    )

    print("✅ Database Connected Successfully")

    cursor = db.cursor(dictionary=True)

except Exception as e:
    print("❌ Database Error:", e)