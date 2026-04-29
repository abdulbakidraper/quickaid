#!/usr/bin/env python3
"""
Force Popup Test
Force trigger popup with latest Arduino emergency
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("Force Popup Test - Latest Arduino Emergency")
    print("=" * 45)
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get the most recent Arduino emergency
        cur.execute("""
            SELECT id, room_name, type, status, created_at, message 
            FROM emergencies 
            WHERE type = 'Hardware Button' 
            ORDER BY created_at DESC 
            LIMIT 1
        """)
        
        emergency = cur.fetchone()
        conn.close()
        
        if emergency:
            print(f"Latest Arduino Emergency Found:")
            print(f"  ID: {emergency[0]}")
            print(f"  Room: {emergency[1]}")
            print(f"  Type: {emergency[2]}")
            print(f"  Status: {emergency[3]}")
            print(f"  Time: {emergency[4]}")
            print()
            print("To force popup trigger:")
            print("1. Open admin dashboard")
            print("2. Press F12 for console")
            print("3. Type this command:")
            print()
            print(f"showEmergencyAlert({{")
            print(f"    room_name: '{emergency[1]}',")
            print(f"    type: '{emergency[2]}',")
            print(f"    user: 'Arduino System',")
            print(f"    time: '{emergency[4]}'")
            print(f"}})")
            print()
            print("This should trigger the popup immediately")
            print("If popup appears, the system works - just needs auto-trigger fix")
            print("If popup doesn't appear, the popup function needs fixing")
            
        else:
            print("No Arduino emergencies found")
            print("Press an Arduino button first, then run this test")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
