import hashlib
import secrets
from database.db_connection import get_connection

username = "admin"
password = "Admin@123"

salt = secrets.token_bytes(16)

password_hash = hashlib.pbkdf2_hmac(
    "sha256",
    password.encode(),
    salt,
    600000
)

stored_hash = salt.hex() + ":" + password_hash.hex()

connection = get_connection()

if connection:
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO users (username, password_hash, role)
        VALUES (%s, %s, %s)
        """,
        (username, stored_hash, "Admin")
    )

    connection.commit()

    print("Admin account created successfully!")

    cursor.close()
    connection.close()