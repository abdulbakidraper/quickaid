#!/usr/bin/env python3
"""
Arduino Logging Control
Control Arduino output verbosity in terminal
"""

import sys
import os

def main():
    print("Arduino Logging Control")
    print("=" * 30)
    print("Control Arduino terminal output")
    print()
    
    # Import Arduino manager
    try:
        from arduino_manager import set_arduino_verbose, set_arduino_log_level, arduino_verbose, arduino_log_level
    except ImportError as e:
        print(f"[ERROR] Cannot import arduino_manager: {e}")
        return
    
    print(f"Current status:")
    print(f"  Verbose: {'ON' if arduino_verbose else 'OFF'}")
    print(f"  Log Level: {arduino_log_level}")
    print()
    
    print("Options:")
    print("1. Quiet mode (minimal output)")
    print("2. Normal mode (errors + important info)")
    print("3. Debug mode (all output)")
    print("4. Status check")
    print()
    
    try:
        choice = input("Select option (1-4): ").strip()
        
        if choice == "1":
            set_arduino_verbose(False)
            print("Arduino logging set to QUIET mode")
            print("Only errors will be shown")
            
        elif choice == "2":
            set_arduino_verbose(True)
            set_arduino_log_level("INFO")
            print("Arduino logging set to NORMAL mode")
            print("Important messages and errors will be shown")
            
        elif choice == "3":
            set_arduino_verbose(True)
            set_arduino_log_level("DEBUG")
            print("Arduino logging set to DEBUG mode")
            print("All Arduino messages will be shown")
            
        elif choice == "4":
            print(f"Current status:")
            print(f"  Verbose: {'ON' if arduino_verbose else 'OFF'}")
            print(f"  Log Level: {arduino_log_level}")
            
        else:
            print("Invalid option")
            
    except KeyboardInterrupt:
        print("\nLogging control cancelled")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
