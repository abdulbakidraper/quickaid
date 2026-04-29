#!/usr/bin/env python3
"""
Comprehensive time debugging for popup and table synchronization
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("Comprehensive Time Debug")
    print("=" * 30)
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
            print("Recent emergencies analysis:")
            for i, emergency in enumerate(emergencies, 1):
                print(f"\n{i}. Emergency ID: {emergency['id']}")
                print(f"   Room: {emergency['room_name']}")
                print(f"   Type: {emergency['type']}")
                print(f"   Status: {emergency['status']}")
                print(f"   Created: {emergency['created_at']}")
                print(f"   Popup: {emergency['popup_time']}")
                
                if emergency['popup_time']:
                    if emergency['created_at'] == emergency['popup_time']:
                        print("   ✓ Database times match")
                    else:
                        print("   ✗ Database times don't match")
                        print(f"     Created: {emergency['created_at']}")
                        print(f"     Popup: {emergency['popup_time']}")
                        
                        # Calculate the difference
                        from datetime import datetime
                        created_dt = datetime.strptime(str(emergency['created_at']), '%Y-%m-%d %H:%M:%S')
                        popup_dt = datetime.strptime(str(emergency['popup_time']), '%Y-%m-%d %H:%M:%S')
                        diff = popup_dt - created_dt
                        print(f"     Difference: {diff}")
                else:
                    print("   ✗ Popup time is NULL")
        
        print("\n" + "="*50)
        print("DEBUGGING INSTRUCTIONS:")
        print("1. Press Arduino button to trigger new emergency")
        print("2. Check browser console for debug messages:")
        print("   - 'Popup received emergency data:'")
        print("   - 'Using emergency time:'")
        print("   - 'Popup time display:'")
        print("3. Compare popup time with table time")
        print("4. If they don't match, note the exact difference")
        print("5. The issue might be in time formatting or data source")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
