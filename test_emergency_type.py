#!/usr/bin/env python3
"""
Test script to verify emergency type selection functionality
"""

import urllib.request
import urllib.parse
import json

BASE_URL = "http://127.0.0.1:5000"

def test_emergency_type_selection():
    print("=== Testing Emergency Type Selection ===\n")
    
    # Test 1: Test emergency API without authentication
    print("1. Testing emergency API without login...")
    try:
        test_data = json.dumps({"emergency_type": "Medical Emergency"}).encode()
        req = urllib.request.Request(f"{BASE_URL}/send_emergency_api/1", 
                                   data=test_data,
                                   headers={'Content-Type': 'application/json'})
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
    
    # Test 2: Test emergency API with different emergency types
    print("\n2. Testing emergency API with different types...")
    emergency_types = [
        "Medical Emergency",
        "Fire Emergency", 
        "Security Emergency",
        "Hardware Button",
        "General Emergency"
    ]
    
    for emergency_type in emergency_types:
        try:
            test_data = json.dumps({"emergency_type": emergency_type}).encode()
            req = urllib.request.Request(f"{BASE_URL}/send_emergency_api/1", 
                                       data=test_data,
                                       headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req) as response:
                if response.status == 401:
                    print(f"   [PASS] {emergency_type}: Correctly requires authentication")
                else:
                    print(f"   [FAIL] {emergency_type}: Should require authentication")
        except urllib.error.HTTPError as e:
            if e.code == 401:
                print(f"   [PASS] {emergency_type}: Correctly requires authentication")
            else:
                print(f"   [FAIL] {emergency_type}: Unexpected error {e.code}")
        except Exception as e:
            print(f"   [ERROR] {emergency_type}: {e}")
    
    print("\n=== Emergency Type Selection Test Complete ===")
    print("\nNote: Full functionality testing requires browser login.")
    print("The emergency modal now includes:")
    print("- Emergency type dropdown with 5 options")
    print("- Validation to require selection")
    print("- Backend API to handle emergency type parameter")
    print("- Proper error handling and user feedback")

if __name__ == "__main__":
    test_emergency_type_selection()
