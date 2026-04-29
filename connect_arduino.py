#!/usr/bin/env python3
"""
Arduino Auto-Connect Script
Attempts to connect to Arduino and verify functionality
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from arduino_manager import (
    get_connection_status, 
    connect_to_arduino,
    cleanup_arduino_connection,
    trigger_arduino_buzzer,
    stop_arduino_buzzer
)
import serial.tools.list_ports

def main():
    print("ARDUINO AUTO-CONNECT")
    print("=" * 30)
    print()
    
    # Check current status
    print("1. Checking current status...")
    status = get_connection_status()
    if status['connected']:
        print(f"Arduino already connected to {status['port']}")
        print("Testing connection...")
        test_connection()
        return
    
    print("Arduino not connected. Attempting to connect...")
    print()
    
    # Find available ports
    print("2. Scanning for Arduino ports...")
    ports = serial.tools.list_ports.comports()
    arduino_ports = []
    
    for port in ports:
        description = port.description.lower()
        if 'arduino' in description or 'ch340' in description or 'cp210' in description:
            arduino_ports.append(port)
            print(f"Found Arduino-compatible port: {port.device} - {port.description}")
    
    if not arduino_ports:
        print("No Arduino-compatible ports found.")
        print("Available ports:")
        for port in ports:
            print(f"  {port.device}: {port.description}")
        print()
        print("Please:")
        print("1. Connect Arduino via USB")
        print("2. Check Arduino power LED is on")
        print("3. Run this script again")
        return
    
    print()
    print("3. Attempting to connect...")
    
    # Try to connect to each Arduino port
    for port in arduino_ports:
        print(f"Trying {port.device}...")
        try:
            result = connect_to_arduino(port.device)
            if result:
                print(f"Successfully connected to Arduino on {port.device}")
                time.sleep(2)  # Wait for connection to stabilize
                test_connection()
                return
            else:
                print(f"Failed to connect to {port.device}")
        except Exception as e:
            print(f"Error connecting to {port.device}: {e}")
    
    print("Failed to connect to any Arduino port.")
    print()
    print("Manual steps:")
    print("1. Check Arduino is powered on")
    print("2. Try different USB cable")
    print("3. Try different USB port")
    print("4. Check Arduino drivers in Device Manager")

def test_connection():
    """Test Arduino connection functionality"""
    print()
    print("4. Testing Arduino connection...")
    
    # Test buzzer
    try:
        print("Testing buzzer...")
        trigger_arduino_buzzer("TEST")
        time.sleep(1)
        stop_arduino_buzzer()
        print("Buzzer test completed")
    except Exception as e:
        print(f"Buzzer test failed: {e}")
    
    # Check final status
    status = get_connection_status()
    print()
    print("CONNECTION STATUS:")
    print(f"Connected: {status['connected']}")
    print(f"Port: {status['port']}")
    print(f"Alarm Enabled: {status['alarm_enabled']}")
    
    if status['connected']:
        print()
        print("Arduino is connected and ready!")
        print("Press Arduino buttons to test emergency detection.")
        print("Watch the Flask console for button press messages.")
    else:
        print()
        print("Connection failed. Please check Arduino and try again.")

if __name__ == "__main__":
    main()
