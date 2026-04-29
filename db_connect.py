import mysql.connector
from mysql.connector import Error

# Single database connection (merged quickaid + quickaid_user)
def get_db_connection():
    """Connect to quickie database"""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="quickie",
            port=3306
        )
        return conn
    except Error as e:
        print(f"[DB ERROR] Failed to connect to quickie database: {e}")
        raise

# Legacy function - now redirects to main database
def get_user_db_connection():
    """Connect to quickie database (legacy function)"""
    return get_db_connection()
