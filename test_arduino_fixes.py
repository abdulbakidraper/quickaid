#!/usr/bin/env python3
"""
Comprehensive test script for Arduino connection fixes
Tests all the improvements made to handle COM7 permission errors
"""

import sys
import time
from arduino_manager import (
    connect_to_arduino, 
    trigger_arduino_buzzer, 
    stop_arduino_buzzer,
    get_connection_status,
    cleanup_arduino_connection,
    find_arduino_port,
    release_port
)

def test_port_detection():
    """Test Arduino port detection"""
    print("=" * 60)
    print("TEST 1: Arduino Port Detection")
    print("=" * 60)
    
    port = find_arduino_port()
    if port:
        print(f"[OK] Arduino detected on {port}")
        return port
    else:
        print("[ERROR] No Arduino detected")
        return None

def test_connection_with_retry():
    """Test connection with retry mechanism"""
    print("\n" + "=" * 60)
    print("TEST 2: Connection with Retry Mechanism")
    print("=" * 60)
    
    print("Attempting to connect to Arduino...")
    ser = connect_to_arduino()
    
    if ser:
        print(f"[OK] Successfully connected to {ser.port}")
        return True
    else:
        print("[ERROR] Failed to connect after retries")
        return False

def test_buzzer_functionality():
    """Test buzzer trigger and stop functionality"""
    print("\n" + "=" * 60)
    print("TEST 3: Buzzer Functionality")
    print("=" * 60)
    
    print("Testing buzzer trigger...")
    buzz_result = trigger_arduino_buzzer("Test Room")
    
    if buzz_result:
        print("[OK] Buzzer triggered successfully")
        time.sleep(1)  # Wait for buzzer to sound
        
        print("Testing buzzer stop...")
        stop_result = stop_arduino_buzzer()
        
        if stop_result:
            print("[OK] Buzzer stopped successfully")
            return True
        else:
            print("[ERROR] Failed to stop buzzer")
            return False
    else:
        print("[ERROR] Failed to trigger buzzer")
        return False

def test_connection_status():
    """Test connection status reporting"""
    print("\n" + "=" * 60)
    print("TEST 4: Connection Status Reporting")
    print("=" * 60)
    
    status = get_connection_status()
    print(f"Connection status: {status}")
    
    if status['connected']:
        print(f"[OK] Connected to {status['port']}")
        print(f"[OK] Alarm enabled: {status['alarm_enabled']}")
        return True
    else:
        print("[ERROR] Not connected")
        return False

def test_port_release():
    """Test port release functionality"""
    print("\n" + "=" * 60)
    print("TEST 5: Port Release Functionality")
    print("=" * 60)
    
    port = find_arduino_port()
    if port:
        print(f"Testing port release for {port}...")
        release_port(port)
        print("[OK] Port release completed")
        return True
    else:
        print("[ERROR] No port to test release")
        return False

def test_error_recovery():
    """Test error recovery mechanisms"""
    print("\n" + "=" * 60)
    print("TEST 6: Error Recovery Mechanisms")
    print("=" * 60)
    
    # Test multiple rapid connection attempts
    print("Testing rapid connection attempts...")
    success_count = 0
    
    for i in range(3):
        ser = connect_to_arduino()
        if ser:
            success_count += 1
            print(f"[OK] Attempt {i+1}: Success")
        else:
            print(f"[ERROR] Attempt {i+1}: Failed")
        time.sleep(1)
    
    print(f"Success rate: {success_count}/3")
    return success_count >= 2

def test_cleanup():
    """Test cleanup functionality"""
    print("\n" + "=" * 60)
    print("TEST 7: Cleanup Functionality")
    print("=" * 60)
    
    print("Testing cleanup...")
    cleanup_arduino_connection()
    
    # Check if cleanup was successful
    status = get_connection_status()
    if not status['connected']:
        print("[OK] Cleanup successful - connection closed")
        return True
    else:
        print("[ERROR] Cleanup failed - connection still active")
        return False

def main():
    """Run all tests"""
    print("Arduino Connection Fix Test Suite")
    print("This test validates all improvements for COM7 permission issues")
    print("Make sure Arduino is connected via USB before running tests")
    
    # Run all tests
    tests = [
        ("Port Detection", test_port_detection),
        ("Connection with Retry", test_connection_with_retry),
        ("Buzzer Functionality", test_buzzer_functionality),
        ("Connection Status", test_connection_status),
        ("Port Release", test_port_release),
        ("Error Recovery", test_error_recovery),
        ("Cleanup", test_cleanup)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"[ERROR] {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST RESULTS SUMMARY")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results.items():
        status = "PASS" if result else "FAIL"
        symbol = "[OK]" if result else "[ERROR]"
        print(f"{symbol} {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("[SUCCESS] All tests passed! Arduino connection fixes are working correctly.")
    elif passed >= total * 0.7:
        print("[WARNING] Most tests passed. Some issues may remain.")
    else:
        print("[ERROR] Multiple tests failed. Further investigation needed.")
    
    print("\nTroubleshooting Tips:")
    print("1. If connection tests fail, close Arduino IDE Serial Monitor")
    print("2. Unplug and reconnect Arduino USB cable")
    print("3. Run as Administrator if permission errors persist")
    print("4. Check Device Manager for COM port conflicts")

if __name__ == "__main__":
    main()
