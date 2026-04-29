#!/usr/bin/env python3
"""
Trigger Test Emergency
Creates a test emergency to demonstrate popup functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_db_connection

def main():
    print("Creating Test Emergency...")
    print("=" * 30)
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Insert a test emergency
        cur.execute(
            "INSERT INTO emergencies (room_id, room_name, type, status, message) VALUES (%s, %s, %s, %s, %s)",
            (1, "Test Room 101", "Medical Emergency", "active", "Test emergency for popup demonstration")
        )
        
        conn.commit()
        conn.close()
        
        print("✅ Test emergency created successfully!")
        print("📡 Emergency broadcast should trigger popup")
        print("🎯 Check your admin dashboard for popup alert")
        print()
        print("Emergency Details:")
        print("  Room: Test Room 101")
        print("  Type: Medical Emergency")
        print("  Status: Active")
        print()
        print("The popup should appear in top-right corner within 2 seconds")
        
    except Exception as e:
        print(f"❌ Error creating test emergency: {e}")

if __name__ == "__main__":
    main()
