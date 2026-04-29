#!/usr/bin/env python3
import sys
import json
sys.path.append('.')
from db_connect import get_db_connection

def test_get_all_emergencies():
    """Test what the get_all_emergencies API would return"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        print("=== Testing get_all_emergencies Query ===")
        cur.execute("""
            SELECT e.id, r.room_name, e.status, e.type, e.created_at
            FROM emergencies e
            JOIN rooms r ON r.id = e.room_id
            ORDER BY e.created_at DESC
            LIMIT 5
        """)
        
        data = cur.fetchall()
        
        print(f"Query returned {len(data)} records:")
        print("-" * 80)
        
        for record in data:
            print(f"Record ID: {record.get('id')}")
            print(f"Room Name: {record.get('room_name')}")
            print(f"Status: {record.get('status')}")
            print(f"Type: {record.get('type')}")
            print(f"Created At: {record.get('created_at')}")
            print(f"Full record: {json.dumps(record, default=str)}")
            print("-" * 40)
        
        conn.close()
        
        # Test what would be sent to frontend
        print("\n=== JSON Response Simulation ===")
        print(json.dumps(data, default=str, indent=2))
        
    except Exception as e:
        print(f"Error testing query: {e}")

if __name__ == "__main__":
    test_get_all_emergencies()
