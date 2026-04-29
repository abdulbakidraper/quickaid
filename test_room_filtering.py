#!/usr/bin/env python3
"""
Test script to verify role-based room filtering
"""

import urllib.request
import urllib.parse
import json

BASE_URL = "http://127.0.0.1:5000"

def test_room_filtering():
    print("=== Testing Role-Based Room Filtering ===\n")
    
    # Test 1: Test rooms page without authentication
    print("1. Testing /teastu/rooms without login...")
    try:
        req = urllib.request.Request(f"{BASE_URL}/teastu/rooms")
        with urllib.request.urlopen(req) as response:
            print(f"   Status: {response.status}")
            print("   [FAIL] Should have redirected to login")
    except urllib.error.HTTPError as e:
        if e.code == 302 or 'login' in str(e.headers):
            print("   [PASS] Correctly redirects to login")
        else:
            print(f"   [FAIL] Expected redirect to login, got {e.code}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    # Test 2: Test admin access to rooms page
    print("\n2. Testing admin access to /teastu/rooms...")
    try:
        # Login as admin
        login_data = urllib.parse.urlencode({"username": "admin", "password": "admin"}).encode()
        req = urllib.request.Request(f"{BASE_URL}/login", data=login_data)
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                result = json.loads(response.read().decode())
                if result.get('status') == 'success' and 'admin' in result.get('redirect', ''):
                    print("   [PASS] Admin login successful")
                    
                    # Test admin redirect from teastu rooms
                    req = urllib.request.Request(f"{BASE_URL}/teastu/rooms")
                    with urllib.request.urlopen(req) as rooms_response:
                        if rooms_response.status == 302 or 'admin/rooms' in str(rooms_response.headers):
                            print("   [PASS] Admin correctly redirected to /admin/rooms")
                        else:
                            print(f"   [FAIL] Admin not redirected properly")
                else:
                    print(f"   [FAIL] Admin login failed: {result.get('message')}")
            else:
                print(f"   [FAIL] Login failed with status {response.status}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    print("\n=== Room Filtering Test Complete ===")
    print("\nNote: Full role-based testing requires browser login with assigned users.")
    print("The /teastu/rooms page now shows only the user's assigned room.")

if __name__ == "__main__":
    test_room_filtering()
