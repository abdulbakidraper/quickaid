#!/usr/bin/env python3
"""
Silent Arduino Mode
Reduces all Arduino terminal output to minimum
"""

def main():
    try:
        # Import and set Arduino to silent mode
        from arduino_manager import set_arduino_verbose, set_arduino_log_level
        
        # Set to completely silent mode
        set_arduino_verbose(False)
        set_arduino_log_level("ERROR")
        
        print("Arduino output reduced to minimum")
        print("Only critical errors will be shown")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
