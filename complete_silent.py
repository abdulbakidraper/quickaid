#!/usr/bin/env python3
"""
Complete Silent Mode
Completely suppresses all Arduino output
"""

def main():
    try:
        # Import Arduino manager and set to completely silent
        from arduino_manager import set_arduino_verbose, set_arduino_log_level
        
        # Set to completely silent - no output at all
        set_arduino_verbose(False)
        set_arduino_log_level("NONE")  # Custom level for no output
        
        print("Arduino output completely suppressed")
        print("No Arduino messages will be shown")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
