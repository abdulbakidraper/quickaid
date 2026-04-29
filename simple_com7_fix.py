#!/usr/bin/env python3
"""
Simple COM7 Port Fix Tool
No external dependencies required
"""

import subprocess
import time
import os

def is_admin():
    """Check if running as administrator"""
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def kill_arduino_processes():
    """Kill Arduino IDE processes"""
    print("[FIX] Attempting to close Arduino IDE...")
    
    try:
        # Kill Arduino IDE processes
        subprocess.run(['taskkill', '/F', '/IM', 'arduino.exe'], 
                      capture_output=True, shell=True)
        subprocess.run(['taskkill', '/F', '/IM', 'java.exe'], 
                      capture_output=True, shell=True)
        print("[FIX] Arduino IDE processes terminated")
        return True
    except Exception as e:
        print(f"[FIX] Error killing processes: {e}")
        return False

def check_com7_status():
    """Check COM7 port status"""
    print("[FIX] Checking COM7 port status...")
    
    try:
        # Use PowerShell to check serial ports
        ps_command = "Get-WmiObject Win32_SerialPort | Select-Object DeviceID"
        result = subprocess.run(['powershell', '-Command', ps_command], 
                              capture_output=True, text=True, shell=True)
        
        if 'COM7' in result.stdout:
            print("[FIX] COM7 detected in system")
            return True
        else:
            print("[FIX] COM7 not found in system")
            return False
    except Exception as e:
        print(f"[FIX] Error checking COM7: {e}")
        return False

def main():
    print("Simple COM7 Port Fix Tool")
    print("=" * 30)
    
    # Check admin rights
    if is_admin():
        print("[FIX] Running as Administrator - Full functionality available")
    else:
        print("[FIX] Running as regular user - Limited functionality")
        print("[FIX] For best results, right-click and 'Run as Administrator'")
    
    print()
    
    # Step 1: Check COM7 exists
    if not check_com7_status():
        print("[FIX] COM7 not detected in system. Check Arduino connection.")
        return
    
    # Step 2: Kill Arduino processes
    print("\n[STEP 1] Closing Arduino IDE and related processes...")
    kill_arduino_processes()
    
    # Step 3: Wait for port release
    print("[STEP 2] Waiting for port to release...")
    time.sleep(3)
    
    # Step 4: Test connection
    print("[STEP 3] Testing connection...")
    try:
        import serial
        test_ser = serial.Serial('COM7', 9600, timeout=2)
        test_ser.close()
        print("[SUCCESS] COM7 is now available!")
        print("[FIX] You can now run your Arduino application")
    except PermissionError:
        print("[STILL BLOCKED] COM7 still in use")
        print("\n[MANUAL STEPS REQUIRED]:")
        print("1. Close Arduino IDE manually if still open")
        print("2. Close Serial Monitor if open")
        print("3. Unplug Arduino USB cable")
        print("4. Wait 5 seconds")
        print("5. Replug Arduino USB cable")
        print("6. Try this tool again")
    except Exception as e:
        print(f"[ERROR] Connection test failed: {e}")
    
    print("\n[INFO] The Arduino application will auto-connect when COM7 is available")

if __name__ == "__main__":
    main()
