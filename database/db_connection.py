
import mysql.connector
import streamlit as st


def get_connection():

    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="smart_attendance",
            port=3306,
            connection_timeout=10
        )

        if connection.is_connected():
            return connection

        st.error("Database connection could not be established.")
        return None

    except mysql.connector.Error as error:
        st.error(f"Database Connection Failed: {error}")
        return None
