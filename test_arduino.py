#!/usr/bin/env python3
"""Test Arduino connection for QuickAid"""

from arduino_manager import connect_to_arduino, start_arduino_listener, trigger_arduino_buzzer

def on_button_pressed(room):
    """Called when Arduino button is pressed"""
    print(f"[TEST] Emergency button pressed in {room}")
    print(f"[TEST] This would trigger an emergency alert in the system")

def should_buzz(room):
    """Determine if buzzer should sound"""
    print(f"[TEST] Checking if should buzz for {room}")
    return True  # Always buzz for testing

if __name__ == "__main__":
    print("=" * 50)
    print("QUICKAID ARDUINO TEST")
    print("=" * 50)
    
    # Test connection
    print("\n[1] Testing Arduino connection...")
    ser = connect_to_arduino()
    
    if ser:
        print("[✓] Arduino connected successfully!")
        
        # Start listener
        print("\n[2] Starting Arduino listener...")
        print("   - Waiting for button presses (ROOM1, ROOM2, ROOM3)")
        print("   - Press buttons on your Arduino to test")
        start_arduino_listener(on_button_pressed, should_buzz)
        
        # Keep running
        print("\n[3] Test running... Press buttons on Arduino")
        print("   Press Ctrl+C to stop\n")
        
        try:
            while True:
                pass
        except KeyboardInterrupt:
            print("\n[TEST] Stopped by user")
    else:
        print("[✗] Arduino not found!")
        print("   Make sure Arduino is connected and port is correct")
