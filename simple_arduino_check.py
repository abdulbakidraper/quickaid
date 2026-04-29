#!/usr/bin/env python3
"""
Simple Arduino Connection Check
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from arduino_manager import get_connection_status
import serial.tools.list_ports

def main():
    print("ARDUINO CONNECTION CHECK")
    print("=" * 30)
    print()
    
    # Check connection status
    status = get_connection_status()
    print(f"Connected: {status['connected']}")
    print(f"Port: {status['port']}")
    print(f"Alarm Enabled: {status['alarm_enabled']}")
    print()
    
    if not status['connected']:
        print("ARDUINO NOT CONNECTED")
        print()
        print("TROUBLESHOOTING:")
        print("1. Check Arduino is plugged in via USB")
        print("2. Check Arduino power LED is on")
        print("3. Check correct COM port")
        print("4. Check Arduino drivers")
        print("5. Check if port is in use")
        print()
        
        # Show available ports
        print("AVAILABLE PORTS:")
        ports = serial.tools.list_ports.comports()
        if ports:
            for port in ports:
                print(f"  {port.device}: {port.description}")
        else:
            print("  No serial ports found")
        
        print()
        print("TO FIX:")
        print("1. Unplug and reconnect Arduino")
        print("2. Try different USB port")
        print("3. Restart your computer")
        print("4. Check Device Manager for Arduino")
        print("5. Restart the Flask application")
        
    else:
        print("ARDUINO IS CONNECTED")
        print()
        print("If buttons don't work:")
        print("1. Check Arduino code is uploaded")
        print("2. Check button wiring")
        print("3. Check pull-up resistors")
        print("4. Test with Arduino Serial Monitor")

if __name__ == "__main__":
    main()
