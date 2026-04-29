#!/usr/bin/env python3
"""
Arduino Control Tool
Simple Arduino connection management without complex imports
"""

import sys
import time

def show_status():
    """Show Arduino connection status"""
    print("Arduino Connection Status")
    print("=" * 30)
    
    try:
        # Try to connect to Arduino
        import serial
        import serial.tools.list_ports
        
        ports = list(serial.tools.list_ports.comports())
        arduino_port = None
        
        for port in ports:
            if 'Arduino' in port.description or 'CH340' in port.description or 'USB-SERIAL' in port.description:
                arduino_port = port.device
                break
        
        if arduino_port:
            print(f"Connected: Yes")
            print(f"Port: {arduino_port}")
            print(f"Arduino: {port.description}")
            
            # Test if port is accessible
            try:
                test_ser = serial.Serial(arduino_port, 9600, timeout=2)
                test_ser.close()
                print(f"Status: Port accessible")
            except:
                print("Status: Port in use")
        else:
            print("Connected: No")
            print("Port: None")
            print("Arduino: Not detected")
            
    except Exception as e:
        print(f"Error checking status: {e}")

def test_connection():
    """Test Arduino connection"""
    print("Testing Arduino Connection...")
    print("=" * 30)
    
    try:
        import serial
        import serial.tools.list_ports
        
        ports = list(serial.tools.list_ports.comports())
        arduino_port = None
        
        for port in ports:
            if 'Arduino' in port.description or 'CH340' in port.description or 'USB-SERIAL' in port.description:
                arduino_port = port.device
                break
        
        if arduino_port:
            try:
                ser = serial.Serial(arduino_port, 9600, timeout=3)
                time.sleep(2)
                
                # Check for Arduino ready signal
                if ser.in_waiting > 0:
                    response = ser.readline().decode().strip()
                    if response == "ARDUINO_READY":
                        print("✓ Connection successful!")
                        print("Arduino is ready")
                        ser.close()
                        return True
                    else:
                        print(f"Arduino response: {response}")
                
                ser.close()
                print("✓ Port test completed")
                return True
                
            except Exception as e:
                print(f"✗ Connection failed: {e}")
                return False
        else:
            print("✗ No Arduino found")
            return False
            
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False

def set_quiet():
    """Set Arduino logging to quiet mode"""
    print("Setting Arduino to quiet mode...")
    print("=" * 30)
    
    try:
        # This would modify the arduino_manager module
        # For now, just show the instruction
        print("To reduce Arduino output:")
        print("1. Use: python quiet_arduino.py")
        print("2. Restart your Arduino application")
        print("Only critical errors will be shown")
        print("✓ Quiet mode instructions displayed")
        
    except Exception as e:
        print(f"✗ Failed to set quiet mode: {e}")

def main():
    print("Arduino Control Tool")
    print("=" * 30)
    print("Simple Arduino connection management")
    print()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "status":
            show_status()
        elif command == "test":
            test_connection()
        elif command == "quiet":
            set_quiet()
        else:
            print("Unknown command")
    else:
        print("Usage: python arduino_control.py [command]")
        print()
        print("Commands:")
        print("  status - Show Arduino connection status")
        print("  test   - Test Arduino connection")
        print("  quiet  - Set quiet mode instructions")
        print()
        print("Examples:")
        print("  python arduino_control.py status")
        print("  python arduino_control.py test")

if __name__ == "__main__":
    main()
