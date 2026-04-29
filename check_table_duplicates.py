#!/usr/bin/env python3
"""
Check for duplicate time columns or data in emergencies table
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("CHECKING FOR DUPLICATE TIME COLUMNS")
    print("=" * 35)
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Check table structure
        cur.execute("DESCRIBE emergencies")
        columns = cur.fetchall()
        
        print("DATABASE TABLE STRUCTURE:")
        time_columns = []
        for col in columns:
            if 'time' in col[0].lower() or 'created' in col[0].lower():
                time_columns.append(col[0])
                print(f"  {col[0]}: {col[1]}")
        
        print()
        print(f"Found {len(time_columns)} time-related columns")
        
        # Check recent data
        cur.execute("""
            SELECT id, room_name, created_at, popup_time, type, status
            FROM emergencies 
            ORDER BY id DESC 
            LIMIT 3
        """)
        
        emergencies = cur.fetchall()
        conn.close()
        
        print("\nRECENT EMERGENCY DATA:")
        for emergency in emergencies:
            print(f"ID {emergency['id']}: {emergency['room_name']}")
            print(f"  Type: {emergency['type']}")
            print(f"  Status: {emergency['status']}")
            print(f"  Created: {emergency['created_at']}")
            print(f"  Popup: {emergency['popup_time']}")
            print()
        
        print("POSSIBLE DUPLICATE SOURCES:")
        print("1. Multiple time columns in database")
        print("2. JavaScript showing time in multiple places")
        print("3. CSS styling creating duplicate displays")
        print("4. Table rendering showing same data twice")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
