#!/usr/bin/env python3
"""
Arduino Diagnostics Tool
Check Arduino connection status and troubleshoot issues
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from arduino_manager import (
    get_connection_status, 
    set_arduino_verbose, 
    set_arduino_log_level,
    connect_to_arduino,
    cleanup_arduino_connection,
    trigger_arduino_buzzer,
    stop_arduino_buzzer,
    start_port_monitor,
    stop_port_monitor
)

def main():
    print("ARDUINO DIAGNOSTICS")
    print("=" * 40)
    print()
    
    print("1. CHECKING ARDUINO CONNECTION STATUS")
    print("-" * 40)
    status = get_connection_status()
    print(f"Connected: {'Yes' if status['connected'] else 'No'}")
    print(f"Port: {status['port'] or 'None'}")
    print(f"Alarm Enabled: {'Yes' if status['alarm_enabled'] else 'No'}")
    print()
    
    if not status['connected']:
        print("❌ ARDUINO NOT CONNECTED")
        print()
        print("TROUBLESHOOTING STEPS:")
        print("1. Check Arduino is plugged in via USB")
        print("2. Check Arduino is powered on (LED should be on)")
        print("3. Check correct COM port is selected")
        print("4. Check Arduino drivers are installed")
        print("5. Check if another program is using the port")
        print()
        print("AVAILABLE SERIAL PORTS:")
        import serial.tools.list_ports
        ports = serial.tools.list_ports.comports()
        if ports:
            for port in ports:
                print(f"  - {port.device}: {port.description}")
        else:
            print("  No serial ports found")
        return
    
    print("✅ ARDUINO CONNECTED")
    print()
    
    print("2. TESTING ARDUINO COMMUNICATION")
    print("-" * 40)
    try:
        # Enable verbose logging for testing
        set_arduino_verbose(True)
        set_arduino_log_level("INFO")
        
        print("Testing buzzer...")
        trigger_arduino_buzzer("TEST")
        time.sleep(1)
        stop_arduino_buzzer()
        print("✅ Buzzer test completed")
        
        # Disable verbose logging
        set_arduino_verbose(False)
        set_arduino_log_level("NONE")
        
    except Exception as e:
        print(f"❌ Communication test failed: {e}")
    
    print()
    print("3. CHECKING BUTTON LISTENER")
    print("-" * 40)
    print("Arduino button listener should be running in background.")
    print("Press an Arduino button now to test if it's detected.")
    print("Watch the Flask console for button press messages.")
    print()
    
    print("4. COMMON ISSUES & SOLUTIONS")
    print("-" * 40)
    print("❌ Button press not detected:")
    print("  - Check Arduino code is uploaded correctly")
    print("  - Check button wiring is correct")
    print("  - Check pull-up resistors are used")
    print()
    print("❌ No buzzer sound:")
    print("  - Check buzzer is connected to correct pin")
    print("  - Check buzzer is working (test with 5V)")
    print("  - Check Arduino pin is not damaged")
    print()
    print("❌ Connection drops:")
    print("  - Check USB cable is secure")
    print("  - Check Arduino power supply is stable")
    print("  - Try different USB port")
    print()
    
    print("5. MANUAL TEST")
    print("-" * 40)
    print("To manually test Arduino connection:")
    print("1. Open Arduino IDE")
    print("2. Open Serial Monitor")
    print("3. Set baud rate to 9600")
    print("4. Press Arduino buttons")
    print("5. You should see messages like 'ROOM1', 'ROOM2', 'ROOM3'")
    print()

if __name__ == "__main__":
    main()
