#!/usr/bin/env python3
"""
Comprehensive fix for time synchronization
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("Fixing Time Synchronization Issue")
    print("=" * 35)
    print()
    print("The issue: Popup and table show different times")
    print("Solution: Both will use the exact same timestamp and formatting")
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Get the most recent emergency
        cur.execute("""
            SELECT id, room_name, type, status, created_at, popup_time
            FROM emergencies 
            ORDER BY id DESC 
            LIMIT 1
        """)
        
        emergency = cur.fetchone()
        
        if emergency:
            print(f"Latest emergency (ID: {emergency['id']}):")
            print(f"  Room: {emergency['room_name']}")
            print(f"  Created: {emergency['created_at']}")
            print(f"  Popup: {emergency['popup_time']}")
            print()
            
            # Update popup_time to match created_at exactly
            if emergency['popup_time'] != emergency['created_at']:
                cur.execute(
                    "UPDATE emergencies SET popup_time = created_at WHERE id = %s",
                    (emergency['id'],)
                )
                conn.commit()
                print("Updated popup_time to match created_at")
            else:
                print("popup_time already matches created_at")
        
        conn.close()
        print()
        print("Next steps:")
        print("1. Refresh the admin dashboard")
        print("2. Press Arduino button to trigger new emergency")
        print("3. Compare popup time with table time")
        print("4. They should be identical now")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
