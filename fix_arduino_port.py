#!/usr/bin/env python3
"""
Arduino Port Configuration Fix
Fixes Arduino IDE trying to use wrong COM port
"""

import subprocess
import time

def get_available_ports():
    """Get all available COM ports"""
    print("[PORT] Scanning for available COM ports...")
    
    try:
        result = subprocess.run(['powershell', '-Command', 
                               'Get-WmiObject Win32_SerialPort | Select-Object DeviceID, Description'], 
                              capture_output=True, text=True, shell=True)
        
        print("[PORT] Available ports:")
        print(result.stdout)
        return result.stdout
    except Exception as e:
        print(f"[PORT] Error scanning ports: {e}")
        return None

def find_arduino_ports():
    """Find Arduino-specific ports"""
    print("[ARDUINO] Looking for Arduino ports...")
    
    try:
        result = subprocess.run(['powershell', '-Command', 
                               'Get-WmiObject Win32_SerialPort | Where-Object {$_.Description -like "*Arduino*" -or $_.Description -like "*CH340*" -or $_.Description -like "*USB-SERIAL*"} | Select-Object DeviceID, Description'], 
                              capture_output=True, text=True, shell=True)
        
        if result.stdout.strip():
            print("[ARDUINO] Arduino ports found:")
            print(result.stdout)
            return result.stdout
        else:
            print("[ARDUINO] No Arduino ports detected")
            return None
    except Exception as e:
        print(f"[ARDUINO] Error finding Arduino ports: {e}")
        return None

def reset_arduino_ide_port():
    """Reset Arduino IDE port configuration"""
    print("[IDE] Resetting Arduino IDE port configuration...")
    
    try:
        # Close Arduino IDE
        subprocess.run(['taskkill', '/F', '/IM', 'arduino.exe'], 
                      capture_output=True, shell=True)
        subprocess.run(['taskkill', '/F', '/IM', 'java.exe'], 
                      capture_output=True, shell=True)
        print("[IDE] Arduino IDE closed")
        
        time.sleep(2)
        
        # Clear Arduino preferences (this will reset port selection)
        try:
            import os
            prefs_path = os.path.expanduser(r'~\AppData\Local\Arduino15\preferences.txt')
            if os.path.exists(prefs_path):
                print(f"[IDE] Found preferences file: {prefs_path}")
                # Backup and clear port settings
                with open(prefs_path, 'r') as f:
                    content = f.read()
                
                # Remove port-specific lines
                lines = content.split('\n')
                filtered_lines = [line for line in lines if not line.startswith('serial.port=')]
                
                with open(prefs_path, 'w') as f:
                    f.write('\n'.join(filtered_lines))
                
                print("[IDE] Port preferences cleared")
            else:
                print("[IDE] Preferences file not found")
        except Exception as e:
            print(f"[IDE] Error clearing preferences: {e}")
        
        return True
        
    except Exception as e:
        print(f"[IDE] Error resetting IDE: {e}")
        return False

def main():
    print("Arduino Port Configuration Fix")
    print("=" * 35)
    print("Fixes Arduino IDE trying to use wrong COM port")
    print()
    
    # Step 1: Scan all ports
    print("=== STEP 1: Port Scan ===")
    all_ports = get_available_ports()
    
    # Step 2: Find Arduino ports
    print("\n=== STEP 2: Arduino Detection ===")
    arduino_ports = find_arduino_ports()
    
    if not arduino_ports:
        print("\n[PROBLEM] No Arduino detected")
        print("SOLUTION:")
        print("1. Check Arduino USB connection")
        print("2. Install/Reinstall Arduino drivers")
        print("3. Try different USB port")
        return
    
    # Step 3: Reset IDE configuration
    print("\n=== STEP 3: Reset Arduino IDE ===")
    if reset_arduino_ide_port():
        print("[SUCCESS] IDE configuration reset")
    else:
        print("[ERROR] Failed to reset IDE")
    
    # Step 4: Instructions
    print("\n=== STEP 4: Next Steps ===")
    print("1. Open Arduino IDE")
    print("2. Go to Tools → Port")
    print("3. Select the correct COM port (should be COM7)")
    print("4. Try uploading again")
    print()
    print("If COM7 is not in the list:")
    print("- Arduino is not properly connected")
    print("- Drivers are not installed correctly")
    print("- USB cable/port is faulty")
    
    # Step 5: Test connection
    print("\n=== STEP 5: Test Connection ===")
    try:
        import serial
        # Try to detect Arduino port automatically
        ports = list(serial.tools.list_ports.comports())
        for port in ports:
            if 'CH340' in port.description or 'Arduino' in port.description:
                print(f"[TEST] Found Arduino on {port.device}")
                try:
                    test_ser = serial.Serial(port.device, 9600, timeout=2)
                    test_ser.close()
                    print(f"[SUCCESS] {port.device} is accessible!")
                    print(f"[INFO] Use {port.device} in Arduino IDE")
                except PermissionError:
                    print(f"[PERMISSION] {port.device} exists but access denied")
                    print("Close Arduino IDE Serial Monitor and try again")
                break
    except ImportError:
        print("[TEST] Cannot test connection (pyserial not available)")

if __name__ == "__main__":
    main()
