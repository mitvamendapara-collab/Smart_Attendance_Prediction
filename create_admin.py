
import hashlib
import secrets
import getpass

from database.db_connection import get_connection

username = "admin"
password = getpass.getpass("Set Admin Password: ")

if len(password) < 8:
    print("Password must be at least 8 characters.")
else:
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()

    stored_password = salt + "$" + password_hash

    connection = get_connection()

    if connection:
        cursor = connection.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
                (username, stored_password, "admin")
            )
            connection.commit()
            print("Admin account created successfully!")

        except Exception as error:
            connection.rollback()
            print("Error:", error)

        finally:
            cursor.close()
            connection.close()
