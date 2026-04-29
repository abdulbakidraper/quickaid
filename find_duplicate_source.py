#!/usr/bin/env python3
"""
Find the exact source of duplicate time display
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("FINDING DUPLICATE TIME SOURCE")
    print("=" * 35)
    print()
    print("This will help identify where duplication occurs")
    print()
    
    print("CHECK THESE AREAS:")
    print("1. Popup HTML - multiple time elements")
    print("2. JavaScript - multiple time updates")
    print("3. CSS - visual duplication")
    print("4. Multiple popup instances")
    print("5. Table vs popup time display")
    print()
    
    print("DEBUGGING COMMANDS:")
    print("1. Open browser console (F12)")
    print("2. Trigger emergency popup")
    print("3. Look for these console messages:")
    print("   - 'Popup appeared at:'")
    print("   - 'Popup final time display:'")
    print("   - 'Recording popup appearance time'")
    print("4. Check if any message appears multiple times")
    print()
    
    print("VISUAL INSPECTION:")
    print("1. Right-click on popup time")
    print("2. Select 'Inspect Element'")
    print("3. Look for multiple time elements")
    print("4. Check if same time appears in different popup sections")
    print()
    
    print("COMMON DUPLICATION SOURCES:")
    print("- Multiple calls to showEmergencyAlert()")
    print("- Time display in header and body")
    print("- CSS pseudo-elements showing time")
    print("- JavaScript updating time multiple times")
    print("- Table time showing in popup area")
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Check recent emergencies
        cur.execute("""
            SELECT id, room_name, created_at
            FROM emergencies 
            ORDER BY id DESC 
            LIMIT 3
        """)
        
        emergencies = cur.fetchall()
        conn.close()
        
        print("\nRECENT EMERGENCIES:")
        for emergency in emergencies:
            print(f"ID {emergency['id']}: {emergency['room_name']} at {emergency['created_at']}")
        
    except Exception as e:
        print(f"Database error: {e}")

if __name__ == "__main__":
    main()
