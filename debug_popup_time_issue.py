#!/usr/bin/env python3
"""
Debug why popup shows different time than table
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("Debug: Popup vs Table Time Issue")
    print("=" * 35)
    print()
    print("Table shows: Apr 27, 10:42:02")
    print("Popup shows: 4/27/2026, 2:42:40 AM")
    print()
    print("ISSUE: Popup using different time format and source")
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Get the most recent emergency
        cur.execute("""
            SELECT id, room_name, created_at, popup_time
            FROM emergencies 
            ORDER BY id DESC 
            LIMIT 1
        """)
        
        emergency = cur.fetchone()
        conn.close()
        
        if emergency:
            print(f"Latest emergency (ID: {emergency['id']}):")
            print(f"  Room: {emergency['room_name']}")
            print(f"  Created: {emergency['created_at']}")
            print(f"  Popup: {emergency['popup_time']}")
            print()
            
            # Convert to different formats
            created_dt = emergency['created_at']
            if hasattr(created_dt, 'strftime'):
                us_format = created_dt.strftime('%-m/%-d/%Y, %-I:%-M:%-S %p')
                table_format = created_dt.strftime('%b %d, %H:%M:%S')
                
                print(f"Table format: {table_format}")
                print(f"US format: {us_format}")
                print()
                print("The popup should show: " + table_format)
                print("But it's showing: " + us_format)
        
        print()
        print("SOLUTION:")
        print("1. Popup must use database created_at time")
        print("2. Popup must use same formatting as table")
        print("3. Both should show: Apr 27, 10:42:02")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
