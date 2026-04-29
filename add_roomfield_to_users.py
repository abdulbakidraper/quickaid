#!/usr/bin/env python3
"""
Add room_id column to users table for roomfield database functionality
"""

import mysql.connector
from mysql.connector import Error
from db_connect import get_db_connection

def add_roomfield_column():
    """Add room_id column to users table if it doesn't exist"""
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Check if room_id column already exists
        cur.execute("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'quickie' 
            AND TABLE_NAME = 'users' 
            AND COLUMN_NAME = 'room_id'
        """)
        
        if cur.fetchone():
            print("[ROOMFIELD] room_id column already exists in users table")
            return True
        
        # Add room_id column
        print("[ROOMFIELD] Adding room_id column to users table...")
        cur.execute("""
            ALTER TABLE users 
            ADD COLUMN room_id INT NULL,
            ADD CONSTRAINT fk_users_room 
            FOREIGN KEY (room_id) REFERENCES rooms(id) 
            ON DELETE SET NULL
        """)
        
        conn.commit()
        print("[ROOMFIELD] Successfully added room_id column to users table")
        
        # Show updated table structure
        cur.execute("DESCRIBE users")
        columns = cur.fetchall()
        print("[ROOMFIELD] Updated users table structure:")
        for column in columns:
            print(f"  - {column[0]}: {column[1]} {column[2]} {column[3]} {column[4]}")
        
        return True
        
    except Error as e:
        print(f"[ROOMFIELD ERROR] {e}")
        if conn:
            conn.rollback()
        return False
        
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    print("[ROOMFIELD] Starting roomfield database setup...")
    success = add_roomfield_column()
    
    if success:
        print("[ROOMFIELD] Roomfield database setup completed successfully!")
        print("[ROOMFIELD] Users can now be assigned to rooms via the user management interface")
    else:
        print("[ROOMFIELD] Roomfield database setup failed!")
