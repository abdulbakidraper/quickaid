#!/usr/bin/env python3
"""
Debug database duplicate time recording
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("DEBUGGING DATABASE DUPLICATE TIME RECORDING")
    print("=" * 45)
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Check recent emergencies for duplicate times
        cur.execute("""
            SELECT id, room_name, created_at
            FROM emergencies 
            ORDER BY id DESC 
            LIMIT 5
        """)
        
        emergencies = cur.fetchall()
        
        print("RECENT EMERGENCY RECORDS:")
        for emergency in emergencies:
            print(f"ID {emergency['id']}: {emergency['room_name']}")
            print(f"  Created: {emergency['created_at']}")
        
        print()
        print("POSSIBLE DUPLICATION SOURCES:")
        print("1. Multiple database updates per popup appearance")
        print("2. updateEmergencyTriggerTime called multiple times")
        print("3. Both emergency_broadcast.js and dashboard.js updating database")
        print("4. Database trigger creating duplicate records")
        print()
        print("CONSOLE DEBUG CHECK:")
        print("1. Open browser console (F12)")
        print("2. Trigger emergency popup")
        print("3. Look for these messages:")
        print("   - 'Updating database trigger time to match alert box time:'")
        print("   - 'Database trigger time updated to match alert box time'")
        print("4. Check if these messages appear multiple times")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
