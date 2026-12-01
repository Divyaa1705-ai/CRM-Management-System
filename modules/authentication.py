import hashlib
import hmac

from database.db_connection import get_connection


def authenticate(username, password):

    connection = get_connection()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        query = """
            SELECT password_hash
            FROM users
            WHERE username = %s
        """

        cursor.execute(query, (username,))
        result = cursor.fetchone()

        if result is None:
            return False

        stored_hash = result[0]
        salt_hex, hash_hex = stored_hash.split(":")

        salt = bytes.fromhex(salt_hex)
        original_hash = bytes.fromhex(hash_hex)

        entered_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            600000
        )

        return hmac.compare_digest(
            original_hash,
            entered_hash
        )

    except Exception as error:
        print("Authentication error:", error)
        return False

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()