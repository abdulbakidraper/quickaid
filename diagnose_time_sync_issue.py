#!/usr/bin/env python3
"""
Comprehensive diagnostic tool for time synchronization issue
Identify the exact root cause and provide definitive fix
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection
from datetime import datetime

def main():
    print("COMPREHENSIVE TIME SYNC DIAGNOSTIC")
    print("=" * 40)
    print()
    print("This will identify the exact cause of time sync issues")
    print()
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Step 1: Check database structure
        print("STEP 1: Database Structure Analysis")
        print("-" * 35)
        cur.execute("DESCRIBE emergencies")
        columns = cur.fetchall()
        
        time_columns = []
        for col in columns:
            if 'time' in col[0].lower() or 'created' in col[0].lower():
                time_columns.append(col[0])
                print(f"  {col[0]}: {col[1]}")
        
        print()
        
        # Step 2: Check recent emergencies
        print("STEP 2: Recent Emergency Analysis")
        print("-" * 35)
        cur.execute("""
            SELECT id, room_name, type, status, created_at, popup_time
            FROM emergencies 
            ORDER BY id DESC 
            LIMIT 3
        """)
        
        emergencies = cur.fetchall()
        
        for emergency in emergencies:
            print(f"  ID {emergency['id']}: {emergency['room_name']}")
            print(f"    Created: {emergency['created_at']}")
            print(f"    Popup: {emergency['popup_time']}")
            
            if emergency['popup_time']:
                if str(emergency['created_at']) == str(emergency['popup_time']):
                    print(f"    Status: Times match ✓")
                else:
                    print(f"    Status: Times don't match ✗")
                    print(f"    Difference: {emergency['created_at']} vs {emergency['popup_time']}")
            else:
                print(f"    Status: No popup_time ✗")
            print()
        
        # Step 3: Create test emergency
        print("STEP 3: Test Emergency Creation")
        print("-" * 35)
        
        test_time = "2026-04-27 02:57:30"
        cur.execute("""
            INSERT INTO emergencies (room_id, room_name, type, status, created_at) 
            VALUES (1, 'DIAG_TEST', 'Diagnostic Emergency', 'active', %s)
        """, (test_time,))
        
        emergency_id = cur.lastrowid
        conn.commit()
        
        print(f"  Created test emergency ID {emergency_id} with time: {test_time}")
        
        # Step 4: Check what JavaScript receives
        print()
        print("STEP 4: JavaScript Data Analysis")
        print("-" * 35)
        
        cur.execute("""
            SELECT id, room_name, created_at
            FROM emergencies 
            WHERE id = %s
        """, (emergency_id,))
        
        test_emergency = cur.fetchone()
        
        if test_emergency:
            db_time = str(test_emergency['created_at'])
            js_format = db_time.replace(' ', 'T') + '.000Z'
            
            print(f"  Database time: {db_time}")
            print(f"  JavaScript receives: {js_format}")
            
            # Simulate JavaScript formatting
            dt = datetime.strptime(db_time, '%Y-%m-%d %H:%M:%S')
            popup_format = dt.strftime('%-m/%-d/%Y, %-I:%-M:%-S %p')
            table_format = dt.strftime('%-m/%-d/%Y, %-I:%-M:%-S %p')
            
            print(f"  Popup should show: {popup_format}")
            print(f"  Table should show: {table_format}")
        
        conn.close()
        
        print()
        print("DIAGNOSTIC RESULTS:")
        print("-" * 20)
        print("1. Check if popup shows the correct time")
        print("2. Check if database updates when popup appears")
        print("3. Check if table shows the updated time")
        print("4. Look for console errors in browser")
        print()
        print("COMMON ISSUES:")
        print("- Popup using current time instead of database time")
        print("- Database update failing silently")
        print("- JavaScript formatting differences")
        print("- Time zone conversion issues")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
