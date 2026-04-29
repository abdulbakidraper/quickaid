#!/usr/bin/env python3
"""
Disable All Arduino Output
Completely disables Arduino terminal output
"""

def main():
    try:
        # Import and directly modify Arduino manager globals
        import arduino_manager
        
        # Directly set global variables to disable all output
        arduino_manager.arduino_verbose = False
        arduino_manager.arduino_log_level = "NONE"
        
        print("Arduino output completely disabled")
        print("No Arduino messages will appear in terminal")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
