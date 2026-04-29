#!/usr/bin/env python3
"""
Arduino Listener Manager
Control and monitor Arduino connection status
"""

import sys
import time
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

def show_status():
    """Show current Arduino connection status"""
    print("Arduino Connection Status")
    print("=" * 30)
    
    status = get_connection_status()
    print(f"Connected: {'Yes' if status['connected'] else 'No'}")
    print(f"Port: {status['port'] or 'None'}")
    print(f"Alarm Enabled: {'Yes' if status['alarm_enabled'] else 'No'}")
    print()

def test_connection():
    """Test Arduino connection"""
    print("Testing Arduino Connection...")
    print("=" * 30)
    
    if connect_to_arduino():
        print("✓ Connection successful!")
        print("Arduino is ready for use")
    else:
        print("✗ Connection failed!")
        print("Check Arduino connection and try again")

def test_buzzer():
    """Test Arduino buzzer with emergency pattern (5 seconds)"""
    print("Testing Arduino Buzzer...")
    print("=" * 30)

    if trigger_arduino_buzzer("Test Room"):
        print("✓ Emergency buzzer triggered!")
        print("Waiting 5 seconds for emergency pattern...")
        time.sleep(5)
        stop_arduino_buzzer()
        print("✓ Buzzer stopped!")
    else:
        print("✗ Buzzer test failed!")
        print("Check Arduino connection")

def disconnect():
    """Disconnect Arduino"""
    print("Disconnecting Arduino...")
    print("=" * 30)
    
    # Import cleanup function
    try:
        from arduino_manager import cleanup_arduino_connection
        cleanup_arduino_connection()
        print("✓ Arduino disconnected!")
    except Exception as e:
        print(f"✗ Disconnect failed: {e}")

def main():
    print("Arduino Listener Manager")
    print("=" * 35)
    print("Control Arduino connection and functions")
    print()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "status":
            show_status()
        elif command == "test":
            test_connection()
        elif command == "buzzer":
            test_buzzer()
        elif command == "disconnect":
            disconnect()
        elif command == "monitor":
            print("Starting port monitor...")
            start_port_monitor()
            print("Port monitoring started")
            print("Press Ctrl+C to stop")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\nStopping port monitor...")
                stop_port_monitor()
        else:
            print("Unknown command")
    else:
        print("Usage: python arduinolistener.py [command]")
        print()
        print("Commands:")
        print("  status    - Show connection status")
        print("  test      - Test Arduino connection")
        print("  buzzer    - Test Arduino buzzer")
        print("  disconnect - Disconnect Arduino")
        print("  monitor    - Start port monitoring")
        print()
        print("Examples:")
        print("  python arduinolistener.py status")
        print("  python arduinolistener.py test")
        print("  python arduinolistener.py buzzer")
        print("  python arduinolistener.py disconnect")

if __name__ == "__main__":
    main()
