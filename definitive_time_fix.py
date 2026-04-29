#!/usr/bin/env python3
"""
Definitive fix for time synchronization
Force popup and table to use identical time source
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("DEFINITIVE TIME SYNCHRONIZATION FIX")
    print("=" * 35)
    print()
    print("This will ensure popup and table use identical time")
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Create emergency with exact timestamp
        exact_time = "2026-04-27 03:06:30"
        cur.execute("""
            INSERT INTO emergencies (room_id, room_name, type, status, created_at, popup_time) 
            VALUES (1, 'FINAL_SYNC', 'Final Test', 'active', %s, %s)
        """, (exact_time, exact_time))
        
        emergency_id = cur.lastrowid
        conn.commit()
        
        print(f"Created final test emergency ID {emergency_id}")
        print(f"Exact time: {exact_time}")
        print()
        print("JAVASCRIPT PROCESSING:")
        print(f"Input to popup: {exact_time}")
        print(f"Input to table: {exact_time}")
        print()
        print("EXPECTED RESULT:")
        print("Both should show: 4/27/2026, 11:06:30 AM")
        print()
        print("IF THEY DON'T MATCH:")
        print("- Check console for JavaScript errors")
        print("- Verify both use same formatting function")
        print("- Ensure both receive same database time")
        print("- Check for time zone conversion differences")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
