#!/usr/bin/env python3
"""
Test script to verify original emergency popup notification system
"""

import urllib.request
import urllib.parse
import json

BASE_URL = "http://127.0.0.1:5000"

def test_original_notifications():
    print("=== Testing Original Emergency Popup Notification System ===\n")
    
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
    
    print("\n=== Original Emergency Notification Features ===")
    print("- Emergency popup notification (red overlay)")
    print("- Alarm sound when emergency triggered")
    print("- Shows room name, emergency type, and time")
    print("- 'Dismiss' and 'Go to Emergencies' buttons")
    print("- Real-time monitoring every 1 second")
    print("- Original dashboard layout (no alert cards)")
    
    print("\n=== How to Test ===")
    print("1. Login as admin: http://127.0.0.1:5000/login")
    print("2. Go to admin dashboard: http://127.0.0.1:5000/admin/dashboard")
    print("3. Login as student/teacher in another browser")
    print("4. Trigger emergency from: http://127.0.0.1:5000/teastu/rooms")
    print("5. Watch for original red popup notification")
    print("6. Verify alarm sound plays")
    print("7. Test dismiss and go to emergencies buttons")
    
    print("\n=== Expected Behavior ===")
    print("- Admin dashboard shows original clean layout")
    print("- When user triggers emergency, red popup appears with overlay")
    print("- Popup shows room name, emergency type, and timestamp")
    print("- Alarm sound plays automatically")
    print("- 'Dismiss' button closes popup")
    print("- 'Go to Emergencies' button navigates to emergencies page")
    print("- Emergency count in dashboard card updates")
    
    print("\n=== Emergency Types Supported ===")
    print("- Medical Emergency")
    print("- Fire Emergency")
    print("- Security Emergency")
    print("- Hardware Button")
    print("- General Emergency")
    
    print("\n=== Reverted Changes ===")
    print("- Removed: Active emergencies alert card section")
    print("- Removed: fetchActiveEmergencies function")
    print("- Removed: Real-time emergency list display")
    print("- Kept: Original popup notification system")
    print("- Kept: Emergency monitoring and alerts")

if __name__ == "__main__":
    test_original_notifications()
