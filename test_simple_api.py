#!/usr/bin/env python3
"""
Simple test to verify role-based emergency filtering API endpoints
"""

import urllib.request
import urllib.parse
import json

BASE_URL = "http://127.0.0.1:5000"

def test_api_endpoints():
    print("=== Testing API Endpoints ===\n")
    
    # Test 1: Test user emergencies endpoint without authentication
    print("1. Testing /get_user_emergencies without login...")
    try:
        req = urllib.request.Request(f"{BASE_URL}/get_user_emergencies")
        with urllib.request.urlopen(req) as response:
            print(f"   Status: {response.status}")
            print("   [FAIL] Should have returned 401 unauthorized")
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("   [PASS] Correctly returns 401 unauthorized")
        else:
            print(f"   [FAIL] Expected 401, got {e.code}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    # Test 2: Test admin emergencies endpoint without authentication
    print("\n2. Testing /get_all_emergencies without login...")
    try:
        req = urllib.request.Request(f"{BASE_URL}/get_all_emergencies")
        with urllib.request.urlopen(req) as response:
            print(f"   Status: {response.status}")
            print("   [FAIL] Should have returned 401 unauthorized")
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("   [PASS] Correctly returns 401 unauthorized")
        else:
            print(f"   [FAIL] Expected 401, got {e.code}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    
    print("\n=== API Test Complete ===")
    print("\nNote: Full role-based testing requires browser login.")
    print("The new /get_user_emergencies endpoint filters emergencies")
    print("based on the logged-in user's assigned room.")

if __name__ == "__main__":
    test_api_endpoints()
