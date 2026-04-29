#!/usr/bin/env python3
"""
Arduino Quiet Mode
Sets Arduino logging to minimal output
"""

import sys
import os

def main():
    print("Arduino Quiet Mode")
    print("=" * 25)
    print("Setting Arduino to quiet mode...")
    print()
    
    # Import Arduino manager
    try:
        from arduino_manager import set_arduino_verbose, set_arduino_log_level
        
        # Set to quiet mode
        set_arduino_verbose(False)
        set_arduino_log_level("ERROR")
        
        print("Arduino logging set to QUIET mode")
        print("Only critical errors will be shown")
        print("Arduino system will run with minimal terminal output")
        print()
        print("To restore normal logging:")
        print("  python arduino_logs.py")
        print("  Then select option 2 (Normal mode)")
        
    except ImportError as e:
        print(f"[ERROR] Cannot import arduino_manager: {e}")
        return
    except Exception as e:
        print(f"[ERROR] Failed to set quiet mode: {e}")

if __name__ == "__main__":
    main()
