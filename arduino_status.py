#!/usr/bin/env python3
"""
Arduino Status - Ultra Minimal
Shows only Connected or Not Connected
"""

import sys

def main():
    try:
        import serial
        import serial.tools.list_ports
        
        # Find Arduino
        ports = list(serial.tools.list_ports.comports())
        arduino_port = None
        
        for port in ports:
            if 'Arduino' in port.description or 'CH340' in port.description or 'USB-SERIAL' in port.description:
                arduino_port = port.device
                break
        
        if arduino_port:
            # Test connection
            try:
                ser = serial.Serial(arduino_port, 9600, timeout=1)
                ser.close()
                print("Connected")
            except:
                print("Not Connected")
        else:
            print("Not Connected")
            
    except:
        print("Not Connected")

if __name__ == "__main__":
    main()
