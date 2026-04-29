#!/usr/bin/env python3
"""
Comprehensive debugging tool for emergency trigger issues
"""

import urllib.request
import urllib.parse
import json
import sys

BASE_URL = "http://127.0.0.1:5000"

def test_emergency_trigger_debug():
    print("=== Emergency Trigger Debug Tool ===\n")
    
    print("1. Testing Flask app accessibility...")
    try:
        req = urllib.request.Request(f"{BASE_URL}/")
        with urllib.request.urlopen(req) as response:
            print(f"   [OK] Flask app is running (Status: {response.status})")
    except Exception as e:
        print(f"   [FAIL] Flask app not accessible: {e}")
        return
    
    print("\n2. Testing login endpoint...")
    try:
        login_data = urllib.parse.urlencode({"username": "admin", "password": "admin"}).encode()
        req = urllib.request.Request(f"{BASE_URL}/login", data=login_data)
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                result = json.loads(response.read().decode())
                if result.get('status') == 'success':
                    print(f"   [OK] Login working: {result.get('message', 'Success')}")
                else:
                    print(f"   [FAIL] Login failed: {result.get('message')}")
            else:
                print(f"   [FAIL] Login endpoint error: {response.status}")
    except Exception as e:
        print(f"   [ERROR] Login test failed: {e}")
    
    print("\n3. Testing emergency API endpoint...")
    try:
        # Test without authentication first
        test_data = json.dumps({"emergency_type": "Medical Emergency"}).encode()
        req = urllib.request.Request(f"{BASE_URL}/send_emergency_api/1", 
                                   data=test_data,
                                   headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req) as response:
            print(f"   [FAIL] API should require auth but got: {response.status}")
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print(f"   [OK] API correctly requires authentication (401)")
        else:
            print(f"   [UNEXPECTED] API returned: {e.code}")
    except Exception as e:
        print(f"   [ERROR] API test failed: {e}")
    
    print("\n4. Testing rooms page...")
    try:
        req = urllib.request.Request(f"{BASE_URL}/teastu/rooms")
        with urllib.request.urlopen(req) as response:
            print(f"   [FAIL] Rooms should redirect to login but got: {response.status}")
    except urllib.error.HTTPError as e:
        if e.code == 302 or 302 <= e.code < 400:
            print(f"   [OK] Rooms page correctly redirects to login")
        else:
            print(f"   [INFO] Rooms page response: {e.code}")
    except Exception as e:
        print(f"   [ERROR] Rooms page test failed: {e}")
    
    print("\n=== Debugging Checklist ===")
    print("Please check the following:")
    print("1. Browser Console (F12) for JavaScript errors")
    print("2. Network tab for failed requests")
    print("3. Flask app logs in terminal")
    print("4. User is logged in and has room assignment")
    print("5. Try the 'Test Value' button in the modal")
    print()
    print("Common issues:")
    print("- User not logged in")
    print("- User not assigned to a room")
    print("- JavaScript errors in browser")
    print("- Flask app not running")
    print("- Database connection issues")

def create_test_emergency():
    print("\n=== Creating Test Emergency ===")
    
    # This will help verify the database and API are working
    try:
        # Direct API call (will fail auth but shows endpoint works)
        test_data = json.dumps({"emergency_type": "Test Emergency"}).encode()
        req = urllib.request.Request(f"{BASE_URL}/send_emergency_api/1", 
                                   data=test_data,
                                   headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req) as response:
            print(f"Unexpected success: {response.status}")
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("API endpoint is working (requires auth as expected)")
        else:
            print(f"API error: {e.code}")
    except Exception as e:
        print(f"API test error: {e}")

if __name__ == "__main__":
    test_emergency_trigger_debug()
    create_test_emergency()
