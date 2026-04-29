#!/usr/bin/env python3
"""
Debug time synchronization between popup and table
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("Debug: Time Synchronization Issue")
    print("=" * 35)
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Get the most recent emergency
        cur.execute("""
            SELECT id, room_name, type, status, created_at, popup_time, message
            FROM emergencies 
            ORDER BY id DESC 
            LIMIT 3
        """)
        
        emergencies = cur.fetchall()
        conn.close()
        
        if emergencies:
            print("Recent emergencies:")
            for i, emergency in enumerate(emergencies, 1):
                print(f"  {i}. ID: {emergency['id']}")
                print(f"     Room: {emergency['room_name']}")
                print(f"     Created: {emergency['created_at']}")
                print(f"     Popup: {emergency['popup_time']}")
                print()
                
                if emergency['popup_time']:
                    created_time = emergency['created_at']
                    popup_time = emergency['popup_time']
                    
                    if created_time == popup_time:
                        print("     ✓ Times match perfectly")
                    else:
                        print("     ✗ Times don't match")
                        print(f"       Difference: {created_time} vs {popup_time}")
                else:
                    print("     ✗ Popup time is NULL")
                print()
        else:
            print("No emergencies found")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
