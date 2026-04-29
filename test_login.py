#!/usr/bin/env python3

import mysql.connector
from mysql.connector import Error

def test_login():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="quickaid",
            port=3306
        )
        cur = conn.cursor(dictionary=True)
        
        # Test admin user query
        cur.execute("SELECT * FROM users WHERE username=%s", ('admin',))
        user = cur.fetchone()
        
        print("=== LOGIN TEST RESULTS ===")
        print(f"User found: {user}")
        
        if user:
            print(f"Username: {user['username']}")
            print(f"Password (hashed): {user['password']}")
            print(f"Plain password: admin123")
            print(f"Hashed password: 202cb962ac59075b964b07152d234b70")
            print(f"Password matches: {user['password'] == '202cb962ac59075b964b07152d234b70'}")
        else:
            print("ERROR: Admin user not found!")
            
        conn.close()
        
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_login()
