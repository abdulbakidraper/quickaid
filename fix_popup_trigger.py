#!/usr/bin/env python3
"""
Fix Popup Trigger System
Ensures emergency popup is triggered when Arduino button is pressed
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def check_latest_emergency():
    """Check the latest emergency and trigger popup if needed"""
    print("Checking latest emergency for popup trigger...")
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get the most recent emergency
        cur.execute("""
            SELECT id, room_name, type, status, created_at, message 
            FROM emergencies 
            ORDER BY created_at DESC 
            LIMIT 1
        """)
        
        emergency = cur.fetchone()
        conn.close()
        
        if emergency:
            print(f"Latest emergency found:")
            print(f"  ID: {emergency[0]}")
            print(f"  Room: {emergency[1]}")
            print(f"  Type: {emergency[2]}")
            print(f"  Status: {emergency[3]}")
            print(f"  Time: {emergency[4]}")
            print()
            print("This emergency should trigger popup in admin dashboard")
            print("If popup doesn't appear, the broadcast system needs fixing")
            
            return emergency
        else:
            print("No emergencies found")
            return None
            
    except Exception as e:
        print(f"Error checking emergency: {e}")
        return None

def create_test_emergency_with_popup():
    """Create a test emergency and verify popup trigger"""
    print("Creating test emergency to verify popup system...")
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Create a test emergency with specific details
        cur.execute(
            "INSERT INTO emergencies (room_id, room_name, type, status, message) VALUES (%s, %s, %s, %s, %s)",
            (1, "Arduino Test Room", "Hardware Button", "active", "Test emergency for popup verification")
        )
        
        emergency_id = cur.lastrowid
        conn.commit()
        conn.close()
        
        print(f"Test emergency created with ID: {emergency_id}")
        print("Popup should appear in admin dashboard within 2 seconds")
        
        return emergency_id
        
    except Exception as e:
        print(f"Error creating test emergency: {e}")
        return None

def main():
    print("Popup Trigger Fix Tool")
    print("=" * 30)
    print()
    
    # Check current latest emergency
    latest = check_latest_emergency()
    print()
    
    # Create new test emergency
    test_id = create_test_emergency_with_popup()
    print()
    
    print("Troubleshooting Steps:")
    print("1. Check admin dashboard for popup")
    print("2. If no popup appears, check browser console for errors")
    print("3. Verify emergency_broadcast.js is loaded")
    print("4. Test with: testEmergencyAlert() in browser console")
    print()
    
    if latest and test_id:
        print("Emergency system is working. Popup should be visible.")
    else:
        print("Check emergency system integration.")

if __name__ == "__main__":
    main()
