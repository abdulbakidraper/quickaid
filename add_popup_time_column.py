#!/usr/bin/env python3
"""
Add popup_time column to emergencies table
Fix the database column error
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("Adding popup_time column to emergencies table...")
    print("=" * 45)
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Check if column already exists
        cur.execute("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_NAME = 'emergencies' 
            AND COLUMN_NAME = 'popup_time'
        """)
        
        if cur.fetchone():
            print("popup_time column already exists")
        else:
            # Add the popup_time column
            cur.execute("""
                ALTER TABLE emergencies 
                ADD COLUMN popup_time TIMESTAMP NULL
            """)
            conn.commit()
            print("✅ popup_time column added successfully")
        
        # Verify the column was added
        cur.execute("DESCRIBE emergencies")
        columns = cur.fetchall()
        print("\nCurrent emergencies table columns:")
        for column in columns:
            print(f"  - {column[0]}")
        
        conn.close()
        print("\nDatabase schema updated successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
