
import mysql.connector
import streamlit as st


def get_connection():
    try:
        db = st.secrets["tidb"]

        connection = mysql.connector.connect(
            host=db["host"],
            port=int(db["port"]),
            user=db["user"],
            password=db["password"],
            database=db["database"],
            connection_timeout=15,
            ssl_ca="/etc/ssl/certs/ca-certificates.crt",
            ssl_verify_cert=True,
            ssl_verify_identity=True,
            use_pure=True
        )

        if connection.is_connected():
            return connection

        st.error("Database connection could not be established.")
        return None

    except KeyError:
        st.error("TiDB credentials are missing in Streamlit Secrets.")
        return None

    except mysql.connector.Error as error:
        st.error(f"Database Connection Failed: {error}")
        return None
