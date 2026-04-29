#!/usr/bin/env python3
"""
Arduino to Popup Debug Tool
Debugging the complete Arduino button press to popup alert workflow
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def check_database_emergencies():
    """Check if there are any recent emergencies in database"""
    print("Checking database for recent emergencies...")
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get recent emergencies (last 5 minutes)
        cur.execute("""
            SELECT id, room_name, type, status, created_at, message 
            FROM emergencies 
            WHERE created_at >= NOW() - INTERVAL 5 MINUTE 
            ORDER BY created_at DESC 
            LIMIT 5
        """)
        
        emergencies = cur.fetchall()
        conn.close()
        
        if emergencies:
            print(f"Found {len(emergencies)} recent emergencies:")
            for emergency in emergencies:
                print(f"  ID: {emergency[0]}")
                print(f"  Room: {emergency[1]}")
                print(f"  Type: {emergency[2]}")
                print(f"  Status: {emergency[3]}")
                print(f"  Time: {emergency[4]}")
                print(f"  Message: {emergency[5]}")
                print()
        else:
            print("No recent emergencies found in database")
            
        return emergencies
        
    except Exception as e:
        print(f"Error checking database: {e}")
        return []

def check_arduino_connection():
    """Check Arduino connection status"""
    print("Checking Arduino connection...")
    
    try:
        from arduino_manager import get_connection_status
        status = get_connection_status()
        
        print(f"Arduino Connected: {status['connected']}")
        print(f"Port: {status['port']}")
        print(f"Alarm Enabled: {status['alarm_enabled']}")
        
        return status['connected']
        
    except Exception as e:
        print(f"Error checking Arduino: {e}")
        return False

def test_emergency_creation():
    """Test creating an emergency to trigger popup"""
    print("Testing emergency creation...")
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Create a test emergency
        cur.execute(
            "INSERT INTO emergencies (room_id, room_name, type, status, message) VALUES (%s, %s, %s, %s, %s)",
            (1, "Arduino Test Room", "Hardware Button", "active", "Test emergency from Arduino debug tool")
        )
        
        emergency_id = cur.lastrowid
        conn.commit()
        conn.close()
        
        print(f"Test emergency created with ID: {emergency_id}")
        print("Popup should appear within 2 seconds")
        
        return emergency_id
        
    except Exception as e:
        print(f"Error creating test emergency: {e}")
        return None

def main():
    print("Arduino to Popup Debug Tool")
    print("=" * 40)
    print()
    
    # Step 1: Check Arduino connection
    arduino_connected = check_arduino_connection()
    print()
    
    # Step 2: Check database for recent emergencies
    recent_emergencies = check_database_emergencies()
    print()
    
    # Step 3: Test emergency creation
    print("Creating test emergency to verify popup system...")
    test_id = test_emergency_creation()
    print()
    
    # Step 4: Instructions
    print("Debug Instructions:")
    print("1. If Arduino is connected, press the physical button")
    print("2. Watch terminal for Arduino messages")
    print("3. Check if emergency appears in database")
    print("4. Verify popup appears in admin dashboard")
    print()
    print("Expected Workflow:")
    print("- Arduino button pressed")
    print("- Terminal shows: '[ARDUINO] Button pressed for ROOMX'")
    print("- Emergency recorded in database")
    print("- Popup appears in admin dashboard")
    print()
    
    if arduino_connected and test_id:
        print("System appears ready. Test the physical Arduino button now!")
    else:
        print("System needs attention. Check the issues above.")

if __name__ == "__main__":
    main()
