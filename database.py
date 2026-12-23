import mysql.connector 
from dotenv import load_dotenv
from mysql.connector import pooling
import os

load_dotenv()

connection_pool = pooling.MySQLConnectionPool(
    pool_name="complaint_pool",
    pool_size=5,
    pool_reset_session=True,
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

def get_db_connection():

        return connection_pool.get_connection()
        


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

        if connection:
            connection.close()



# connection = get_db_connection()

# if connection.is_connected():
#     print("MySql Connected successfully")

# connection.close()    