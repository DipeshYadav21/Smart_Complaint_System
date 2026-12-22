import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

def get_db():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        yield connection, cursor

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# connection = get_db_connection()

# if connection.is_connected():
#     print("MySql Connected successfully")

# connection.close()    