#!/usr/bin/env python3
"""
Setup Quickie Database
Creates the quickie database that merges quickaid and quickaid_user databases
"""

import mysql.connector
from mysql.connector import Error

def create_user_database():
    try:
        # Connect to MySQL server (without database)
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=""
        )
        
        if conn.is_connected():
            cursor = conn.cursor()
            
            # Create new unified database
            cursor.execute("CREATE DATABASE IF NOT EXISTS quickie")
            print("✅ Database 'quickie' created successfully")
            
            # Use the new database
            cursor.execute("USE quickie")
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    phone VARCHAR(20),
                    address TEXT,
                    birthdate DATE,
                    role VARCHAR(20) DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            print("✅ Users table created successfully")
            
            conn.commit()
            print("\n🎉 Quickie database setup complete!")
            print("Database: quickie")
            
    except Error as e:
        print(f"❌ Error: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
            print("\n✅ Database connection closed")

if __name__ == "__main__":
    create_user_database()
