#!/usr/bin/env python3
"""
Simple time synchronization debug
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("SIMPLE TIME SYNC DEBUG")
    print("=" * 25)
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Get most recent emergency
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
            
            print("ISSUE ANALYSIS:")
            if emergency['popup_time'] and str(emergency['created_at']) != str(emergency['popup_time']):
                print("PROBLEM: Database times don't match")
                print("SOLUTION: Popup time update not working")
            elif not emergency['popup_time']:
                print("PROBLEM: No popup_time in database")
                print("SOLUTION: Database update failing")
            else:
                print("Database times match - issue in JavaScript")
            
            print()
            print("EXPECTED BEHAVIOR:")
            print("1. Popup appears with database time")
            print("2. Database updates created_at to popup time")
            print("3. Table shows updated time")
            print("4. Both show identical timestamps")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
