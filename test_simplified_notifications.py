#!/usr/bin/env python3
"""
Test script to verify simplified admin emergency notification system
"""

import urllib.request
import urllib.parse
import json

BASE_URL = "http://127.0.0.1:5000"

def test_simplified_notifications():
    print("=== Testing Simplified Admin Emergency Notifications ===\n")
    
    print("1. Testing admin dashboard accessibility...")
    try:
        req = urllib.request.Request(f"{BASE_URL}/admin/dashboard")
        with urllib.request.urlopen(req) as response:
            if response.status == 302 or response.status == 200:
                print(f"   [OK] Admin dashboard accessible (Status: {response.status})")
            else:
                print(f"   [FAIL] Admin dashboard not accessible: {response.status}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    print("\n2. Testing emergencies API...")
    try:
        req = urllib.request.Request(f"{BASE_URL}/get_emergencies")
        with urllib.request.urlopen(req) as response:
            if response.status == 401:
                print(f"   [OK] API requires authentication (401)")
            else:
                print(f"   [INFO] API response: {response.status}")
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print(f"   [OK] API correctly requires authentication")
        else:
            print(f"   [UNEXPECTED] API returned: {e.code}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    print("\n=== Simplified Emergency Notification Features ===")
    print("- Real-time active emergencies display")
    print("- Automatic refresh every 2 seconds")
    print("- Emergency details (room, type, time)")
    print("- NO resolve button (display only)")
    print("- Visual alerts for active emergencies")
    print("- 'No Active Emergencies' status when clear")
    
    print("\n=== How to Test ===")
    print("1. Login as admin: http://127.0.0.1:5000/login")
    print("2. Go to admin dashboard: http://127.0.0.1:5000/admin/dashboard")
    print("3. Login as student/teacher in another browser")
    print("4. Trigger emergency from: http://127.0.0.1:5000/teastu/rooms")
    print("5. Watch admin dashboard for real-time notification")
    print("6. Verify emergency details appear correctly")
    print("7. Confirm NO resolve button is shown")
    
    print("\n=== Expected Behavior ===")
    print("- Admin dashboard shows 'No Active Emergencies' when clear")
    print("- When user triggers emergency, red alert card appears immediately")
    print("- Alert shows room name, emergency type, and timestamp")
    print("- NO resolve button - display only")
    print("- Display updates automatically every 2 seconds")
    print("- Emergency remains visible until resolved via admin emergencies page")
    
    print("\n=== Emergency Types Supported ===")
    print("- Medical Emergency")
    print("- Fire Emergency")
    print("- Security Emergency")
    print("- Hardware Button")
    print("- General Emergency")

if __name__ == "__main__":
    test_simplified_notifications()
