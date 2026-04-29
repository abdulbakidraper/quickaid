#!/usr/bin/env python3
"""
Test script to verify role-based emergency filtering
"""

import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_role_based_emergencies():
    print("=== Testing Role-Based Emergency Filtering ===\n")
    
    # Test 1: Test without login (should be unauthorized)
    print("1. Testing without login...")
    try:
        response = requests.get(f"{BASE_URL}/get_user_emergencies")
        print(f"   Status: {response.status_code}")
        if response.status_code == 401:
            print("   [PASS] Correctly returns unauthorized for unauthenticated access")
        else:
            print(f"   [FAIL] Expected 401, got {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] Error: {e}")
    
    # Test 2: Login as admin
    print("\n2. Logging in as admin...")
    session = requests.Session()
    try:
        login_data = {"username": "admin", "password": "admin"}
        response = session.post(f"{BASE_URL}/login", data=login_data)
        if response.status_code == 200:
            result = response.json()
            if result.get('status') == 'success':
                print("   [PASS] Admin login successful")
            else:
                print(f"   [FAIL] Admin login failed: {result.get('message')}")
                return
        else:
            print(f"   [FAIL] Login failed with status {response.status_code}")
            return
    except Exception as e:
        print(f"   [ERROR] Login error: {e}")
        return
    
    # Test 3: Test admin access to all emergencies
    print("\n3. Testing admin access to all emergencies...")
    try:
        response = session.get(f"{BASE_URL}/get_all_emergencies")
        if response.status_code == 200:
            all_emergencies = response.json()
            print(f"   [PASS] Admin can see {len(all_emergencies)} emergencies")
            if all_emergencies:
                print(f"   Sample emergency: {all_emergencies[0]}")
        else:
            print(f"   [FAIL] Failed to get emergencies: {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] Error: {e}")
    
    # Test 4: Test user-specific endpoint (should work for admin too)
    print("\n4. Testing user-specific endpoint for admin...")
    try:
        response = session.get(f"{BASE_URL}/get_user_emergencies")
        if response.status_code == 200:
            user_emergencies = response.json()
            print(f"   [PASS] Admin can see {len(user_emergencies)} emergencies via user endpoint")
        else:
            print(f"   [FAIL] Failed to get user emergencies: {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] Error: {e}")
    
    # Test 5: Check if teastu emergencies page loads correctly
    print("\n5. Testing teastu emergencies page...")
    try:
        response = session.get(f"{BASE_URL}/teastu/emergencies")
        if response.status_code == 200:
            print("   [PASS] Teastu emergencies page loads successfully")
        else:
            print(f"   [FAIL] Failed to load teastu emergencies page: {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] Error: {e}")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    test_role_based_emergencies()
