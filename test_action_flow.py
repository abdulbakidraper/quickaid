#!/usr/bin/env python3
"""
Test the action sequence: Active -> Pending -> Resolved -> Delete
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("TESTING ACTION SEQUENCE")
    print("=" * 30)
    print("Expected flow: Active -> Pending -> Resolved -> Delete")
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Create test emergency with active status
        cur.execute("""
            INSERT INTO emergencies (room_id, room_name, type, status, created_at, popup_time) 
            VALUES (1, 'ACTION_TEST', 'Test Emergency', 'active', NOW(), NOW())
        """)
        emergency_id = cur.lastrowid
        conn.commit()
        
        print(f"Created test emergency ID {emergency_id} with 'active' status")
        print()
        print("ACTION SEQUENCE TEST:")
        print(f"1. Status: 'active' -> Button: 'Set Pending'")
        print(f"2. Status: 'Pending' -> Button: 'Resolve'")  
        print(f"3. Status: 'Resolved' -> Button: 'Delete'")
        print()
        print("TEST INSTRUCTIONS:")
        print("1. Go to /admin/emergencies")
        print("2. Find emergency ID {emergency_id}")
        print("3. Click 'Set Pending' -> Status becomes 'Pending'")
        print("4. Click 'Resolve' -> Status becomes 'Resolved'")
        print("5. Click 'Delete' -> Emergency removed")
        print()
        print("Expected button changes:")
        print("- Active: Shows 'Set Pending' button")
        print("- Pending: Shows 'Resolve' button")
        print("- Resolved: Shows 'Delete' button")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
