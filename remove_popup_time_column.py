#!/usr/bin/env python3
"""
Remove popup_time column to eliminate duplicate time
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("REMOVING POPUP_TIME COLUMN")
    print("=" * 30)
    print("This will remove the duplicate popup_time column")
    print("Since we now use device time, popup_time is no longer needed")
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Remove the popup_time column
        cur.execute("ALTER TABLE emergencies DROP COLUMN popup_time")
        conn.commit()
        
        print("popup_time column removed successfully!")
        
        # Verify the column is gone
        cur.execute("SHOW COLUMNS FROM emergencies")
        columns = cur.fetchall()
        
        print("\nUpdated table columns:")
        time_cols = []
        for col in columns:
            col_name = col[0]
            if 'time' in col_name.lower() or 'created' in col_name.lower():
                time_cols.append(col_name)
                print(f"  {col_name}")
        
        print(f"\nNow only {len(time_cols)} time column remains")
        print("Duplicate time issue resolved!")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
