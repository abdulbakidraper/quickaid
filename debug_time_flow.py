#!/usr/bin/env python3
"""
Debug the complete time flow from database to popup to table
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("DEBUG: Complete Time Flow Analysis")
    print("=" * 35)
    print()
    print("This will trace the exact time flow through the system")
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
            print(f"  Database created_at: {emergency['created_at']}")
            print(f"  Database popup_time: {emergency['popup_time']}")
            print()
            
            # Show what JavaScript should receive
            db_time = str(emergency['created_at'])
            js_format = db_time.replace(' ', 'T') + '.000Z'
            
            print(f"JavaScript receives: {js_format}")
            print()
            
            # Show what popup should display
            from datetime import datetime
            dt = datetime.strptime(db_time, '%Y-%m-%d %H:%M:%S')
            popup_format = dt.strftime('%-m/%-d/%Y, %-I:%-M:%-S %p')
            
            print(f"Popup should display: {popup_format}")
            print()
            
            # Show what table should display
            table_format = dt.strftime('%-m/%-d/%Y, %-I:%-M:%-S %p')
            
            print(f"Table should display: {table_format}")
            print()
            
            print("DEBUG CHECKLIST:")
            print("1. Does popup show the correct time?")
            print("2. Does database update when popup appears?")
            print("3. Does table show the updated time?")
            print("4. Are both using the same formatting function?")
            print()
            print("COMMON ISSUES:")
            print("- Popup using current time instead of database time")
            print("- Database update not working")
            print("- Different formatting functions")
            print("- Time zone differences")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
