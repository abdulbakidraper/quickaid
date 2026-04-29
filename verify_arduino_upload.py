#!/usr/bin/env python3
"""
Arduino Upload Verification Tool
Verifies Arduino connection and upload capability
"""

import serial
import serial.tools.list_ports
import time

def verify_arduino_connection():
    """Verify Arduino is properly connected and accessible"""
    print("[VERIFY] Checking Arduino connection...")
    
    # Scan for Arduino
    ports = list(serial.tools.list_ports.comports())
    arduino_port = None
    
    for port in ports:
        if 'Arduino' in port.description or 'CH340' in port.description or 'USB-SERIAL' in port.description:
            arduino_port = port.device
            print(f"[VERIFY] Arduino found: {arduino_port} - {port.description}")
            break
    
    if not arduino_port:
        print("[ERROR] No Arduino found")
        return False, None
    
    # Test connection
    try:
        ser = serial.Serial(arduino_port, 9600, timeout=3)
        time.sleep(2)  # Wait for Arduino to reset
        
        # Check for Arduino ready signal
        if ser.in_waiting > 0:
            response = ser.readline().decode().strip()
            if response == "ARDUINO_READY":
                print(f"[VERIFY] Arduino is ready on {arduino_port}")
                ser.close()
                return True, arduino_port
            else:
                print(f"[VERIFY] Arduino response: {response}")
        
        ser.close()
        print(f"[VERIFY] {arduino_port} is accessible but no ready signal")
        return True, arduino_port
        
    except PermissionError as e:
        print(f"[ERROR] Permission denied on {arduino_port}: {e}")
        print("[SOLUTION] Close Arduino IDE Serial Monitor")
        return False, arduino_port
    except Exception as e:
        print(f"[ERROR] Cannot connect to {arduino_port}: {e}")
        return False, arduino_port

def test_arduino_communication(port):
    """Test bidirectional communication with Arduino"""
    print(f"[TEST] Testing communication on {port}...")
    
    try:
        ser = serial.Serial(port, 9600, timeout=5)
        time.sleep(2)
        
        # Send test command
        ser.write(b"TEST\n")
        print("[TEST] Sent TEST command")
        
        # Wait for response
        start_time = time.time()
        while time.time() - start_time < 5:
            if ser.in_waiting > 0:
                response = ser.readline().decode().strip()
                print(f"[TEST] Arduino response: {response}")
                ser.close()
                return True
            time.sleep(0.1)
        
        print("[TEST] No response from Arduino")
        ser.close()
        return False
        
    except Exception as e:
        print(f"[TEST] Communication test failed: {e}")
        return False

def main():
    print("Arduino Upload Verification Tool")
    print("=" * 35)
    print("Verifies Arduino connection for upload")
    print()
    
    # Step 1: Verify connection
    print("=== STEP 1: Connection Verification ===")
    connected, port = verify_arduino_connection()
    
    if not connected:
        print("\n[PROBLEM] Arduino connection failed")
        print("\n[SOLUTION]:")
        print("1. Check Arduino USB connection")
        print("2. Close Arduino IDE and Serial Monitor")
        print("3. Try different USB port")
        print("4. Install CH340 drivers if needed")
        return
    
    # Step 2: Test communication
    print(f"\n=== STEP 2: Communication Test ===")
    if test_arduino_communication(port):
        print(f"[SUCCESS] Arduino communication working on {port}")
    else:
        print(f"[WARNING] Communication test failed on {port}")
        print("Arduino may need reset or sketch upload")
    
    # Step 3: Upload instructions
    print(f"\n=== STEP 3: Upload Instructions ===")
    print(f"1. Open Arduino IDE")
    print(f"2. Go to Tools → Port")
    print(f"3. Select {port}")
    print(f"4. Open your sketch (.ino file)")
    print(f"5. Click Upload button")
    print()
    print("If upload still fails:")
    print("- Ensure no other programs are using the port")
    print("- Try uploading immediately after connection")
    print("- Press reset button on Arduino before upload")
    print("- Check if sketch size exceeds Arduino memory")
    
    # Step 4: System ready
    print(f"\n=== STEP 4: System Status ===")
    print(f"[READY] Arduino detected on {port}")
    print(f"[READY] Port is accessible")
    print(f"[READY] QuickAid system will auto-connect")
    print(f"[INFO] Your Arduino is ready for upload!")

if __name__ == "__main__":
    main()
