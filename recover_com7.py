#!/usr/bin/env python3
"""
Quick COM7 Port Recovery Tool
Run this script to aggressively recover COM7 port access
"""

import sys
import time
from arduino_manager import manual_port_recovery, get_connection_status, start_port_monitor

def main():
    print("COM7 Port Recovery Tool")
    print("=" * 40)
    print("This tool will attempt to recover COM7 port access")
    print("Make sure Arduino is connected via USB")
    print()
    
    # Check current status
    status = get_connection_status()
    print(f"Current status: {status}")
    
    if status['connected']:
        print("Already connected to Arduino!")
        return
    
    # Try manual recovery
    print("\nAttempting manual port recovery...")
    if manual_port_recovery():
        print("SUCCESS: Port recovered and connected!")
        
        # Test connection
        new_status = get_connection_status()
        print(f"New status: {new_status}")
        
    else:
        print("Manual recovery failed. Starting port monitor...")
        print("The system will automatically connect when COM7 becomes available.")
        print()
        print("TO RESOLVE COM7 ACCESS:")
        print("1. Close Arduino IDE (especially Serial Monitor)")
        print("2. Close any terminal programs using COM ports")
        print("3. Unplug and reconnect Arduino USB cable")
        print("4. Run this script as Administrator")
        print()
        print("Port monitoring is now active...")
        
        # Start monitoring
        start_port_monitor()
        
        # Keep script running to monitor
        try:
            while True:
                time.sleep(5)
                status = get_connection_status()
                if status['connected']:
                    print(f"SUCCESS: Automatically connected to {status['port']}!")
                    break
        except KeyboardInterrupt:
            print("\nPort monitoring stopped by user")

if __name__ == "__main__":
    main()
