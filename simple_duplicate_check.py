#!/usr/bin/env python3
"""
Simple check for duplicate time display
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("SIMPLE DUPLICATE TIME CHECK")
    print("=" * 30)
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get table columns
        cur.execute("SHOW COLUMNS FROM emergencies")
        columns = cur.fetchall()
        
        print("EMERGENCIES TABLE COLUMNS:")
        time_cols = []
        for col in columns:
            col_name = col[0]
            if 'time' in col_name.lower() or 'created' in col_name.lower():
                time_cols.append(col_name)
                print(f"  {col_name}")
        
        print(f"\nFound {len(time_cols)} time-related columns")
        
        # Check if there are multiple time columns that might cause duplicates
        if len(time_cols) > 1:
            print("\nPOSSIBLE DUPLICATE ISSUE:")
            print("Multiple time columns found:")
            for col in time_cols:
                print(f"  - {col}")
            print("\nSOLUTION:")
            print("Remove or consolidate duplicate time columns")
        else:
            print("\nNo duplicate time columns in database")
            print("Issue might be in JavaScript display or CSS")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
