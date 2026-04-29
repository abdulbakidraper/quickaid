#!/usr/bin/env python3
"""
COM7 Troubleshooting and Recovery Tool
Complete solution for Arduino COM7 issues
"""

import subprocess
import time
import sys

def check_arduino_connection():
    """Check if Arduino is properly connected"""
    print("[CHECK] Verifying Arduino connection...")
    
    try:
        # Check all COM ports
        result = subprocess.run(['powershell', '-Command', 
                               'Get-WmiObject Win32_SerialPort | Select-Object DeviceID, Description'], 
                              capture_output=True, text=True, shell=True)
        
        print("[CHECK] Available COM ports:")
        print(result.stdout)
        
        if 'COM7' in result.stdout:
            print("[CHECK] COM7 found in system")
            return True
        else:
            print("[CHECK] COM7 NOT found in system")
            return False
            
    except Exception as e:
        print(f"[CHECK] Error checking ports: {e}")
        return False

def run_as_admin_check():
    """Check and suggest running as admin"""
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        if is_admin:
            print("[ADMIN] Running as Administrator")
            return True
        else:
            print("[ADMIN] Running as regular user")
            print("[ADMIN] For better results, run as Administrator")
            return False
    except:
        print("[ADMIN] Cannot check admin status")
        return False

def force_close_arduino():
    """Force close all Arduino-related processes"""
    print("[CLOSE] Force closing Arduino processes...")
    
    processes_to_kill = [
        'arduino.exe',
        'processing-app.exe',
        'java.exe'
    ]
    
    for process in processes_to_kill:
        try:
            subprocess.run(['taskkill', '/F', '/IM', process], 
                          capture_output=True, shell=True)
            print(f"[CLOSE] Killed {process}")
        except:
            pass
    
    time.sleep(2)

def reset_usb_ports():
    """Attempt to reset USB ports (requires admin)"""
    print("[USB] Attempting to reset USB controllers...")
    
    try:
        # Get USB controllers
        ps_command = "Get-WmiObject Win32_USBController | Select-Object Name"
        result = subprocess.run(['powershell', '-Command', ps_command], 
                              capture_output=True, text=True, shell=True)
        
        print("[USB] Found USB controllers:")
        print(result.stdout[:500] + "..." if len(result.stdout) > 500 else result.stdout)
        
        # Note: Actual USB reset requires complex Windows API calls
        # This is just for informational purposes
        print("[USB] USB reset requires manual unplug/replug")
        
    except Exception as e:
        print(f"[USB] Error checking USB: {e}")

def main():
    print("COM7 Arduino Troubleshooting Tool")
    print("=" * 40)
    print("This tool will help resolve COM7 permission errors")
    print()
    
    # Step 1: Check admin rights
    run_as_admin_check()
    print()
    
    # Step 2: Check Arduino connection
    print("=== STEP 1: Checking Arduino Connection ===")
    com7_found = check_arduino_connection()
    
    if not com7_found:
        print("\n[PROBLEM] Arduino not detected on COM7")
        print("\n[IMMEDIATE ACTIONS]:")
        print("1. Check Arduino USB cable is firmly connected")
        print("2. Try a different USB port")
        print("3. Unplug and reconnect Arduino USB cable")
        print("4. Check Device Manager for Arduino drivers")
        print("5. Make sure Arduino is powered on (LED should be lit)")
        print()
        print("After fixing connection, run this tool again")
        return
    
    # Step 3: Force close Arduino
    print("\n=== STEP 2: Closing Arduino IDE ===")
    force_close_arduino()
    
    # Step 4: Reset USB info
    print("\n=== STEP 3: USB Port Information ===")
    reset_usb_ports()
    
    # Step 5: Test connection
    print("\n=== STEP 4: Testing COM7 Access ===")
    try:
        import serial
        test_ser = serial.Serial('COM7', 9600, timeout=3)
        test_ser.close()
        print("[SUCCESS] COM7 is now accessible!")
        print("\n[RESULT] Your Arduino application should now work")
        print("[INFO] The monitoring system will auto-connect when needed")
        
    except PermissionError:
        print("[STILL BLOCKED] COM7 permission denied")
        print("\n[FINAL SOLUTION]:")
        print("1. Close Arduino IDE completely")
        print("2. Unplug Arduino USB cable")
        print("3. Wait 10 seconds")
        print("4. Replug Arduino USB cable")
        print("5. Run this tool as Administrator")
        print("6. Start your Arduino application")
        
    except Exception as e:
        print(f"[ERROR] Connection test failed: {e}")
        print("\n[GENERAL TROUBLESHOOTING]:")
        print("1. Restart computer")
        print("2. Reinstall Arduino drivers")
        print("3. Try different USB cable")
        print("4. Check Arduino hardware")

if __name__ == "__main__":
    main()
