#!/usr/bin/env python3
"""
Minimal Arduino Status
Shows only Arduino connection status - no detailed logs
"""

import sys
import time

def show_simple_status():
    """Show simple Arduino connection status"""
    print("Arduino Status", "=" * 20)
    
    try:
        import serial
        import serial.tools.list_ports
        
        # Find Arduino
        ports = list(serial.tools.list_ports.comports())
        arduino_port = None
        arduino_desc = None
        
        for port in ports:
            if 'Arduino' in port.description or 'CH340' in port.description or 'USB-SERIAL' in port.description:
                arduino_port = port.device
                arduino_desc = port.description
                break
        
        if arduino_port:
            # Test connection
            try:
                ser = serial.Serial(arduino_port, 9600, timeout=2)
                ser.close()
                print(f"Status: Connected")
                print(f"Port: {arduino_port}")
                print(f"Device: {arduino_desc}")
                return True
            except:
                print(f"Status: Not Connected")
                print(f"Port: {arduino_port}")
                print(f"Device: {arduino_desc}")
                return False
        else:
            print("Status: No Arduino Found")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    print("Minimal Arduino Status Checker")
    print("Shows only connection status - no logs")
    print()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "status" or command == "check":
            show_simple_status()
        else:
            print("Usage: python minimal_arduino.py status")
    else:
        show_simple_status()

if __name__ == "__main__":
    main()
