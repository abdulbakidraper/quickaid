#!/usr/bin/env python3
import sys
sys.path.append('.')
from db_connect import get_db_connection

def check_emergency_types():
    """Check what emergency types are currently stored in the database"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        print("=== Checking Emergency Records ===")
        cur.execute("""
            SELECT id, room_id, room_name, type, status, created_at 
            FROM emergencies 
            ORDER BY id DESC 
            LIMIT 10
        """)
        
        records = cur.fetchall()
        if not records:
            print("No emergency records found in database")
            return
            
        print(f"Found {len(records)} recent emergency records:")
        print("-" * 80)
        for record in records:
            print(f"ID: {record[0]}")
            print(f"Room: {record[2]} (ID: {record[1]})")
            print(f"Type: '{record[3]}'")
            print(f"Status: {record[4]}")
            print(f"Created: {record[5]}")
            print("-" * 40)
        
        conn.close()
        
    except Exception as e:
        print(f"Error checking emergency types: {e}")

if __name__ == "__main__":
    check_emergency_types()
