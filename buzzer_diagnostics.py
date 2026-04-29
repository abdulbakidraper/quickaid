#!/usr/bin/env python3
"""
Arduino Buzzer Diagnostics Tool
Check and troubleshoot buzzer functionality
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from arduino_manager import (
    get_connection_status, 
    trigger_arduino_buzzer,
    stop_arduino_buzzer,
    set_arduino_verbose,
    set_arduino_log_level
)

def main():
    print("ARDUINO BUZZER DIAGNOSTICS")
    print("=" * 35)
    print()
    
    # Check Arduino connection first
    print("1. CHECKING ARDUINO CONNECTION")
    print("-" * 35)
    status = get_connection_status()
    print(f"Connected: {status['connected']}")
    print(f"Port: {status['port']}")
    print(f"Alarm Enabled: {status['alarm_enabled']}")
    print()
    
    if not status['connected']:
        print("ARDUINO NOT CONNECTED")
        print("Please connect Arduino first using: python connect_arduino.py")
        return
    
    print("ARDUINO CONNECTED")
    print()
    
    print("2. TESTING BUZZER FUNCTIONALITY")
    print("-" * 35)
    
    # Enable verbose logging to see Arduino communication
    set_arduino_verbose(True)
    set_arduino_log_level("INFO")
    
    try:
        print("Testing buzzer activation...")
        print("You should hear the buzzer sound now.")
        
        # Test buzzer for 3 seconds
        trigger_arduino_buzzer("TEST")
        print("Buzzer activated - listening for 3 seconds...")
        time.sleep(3)
        
        stop_arduino_buzzer()
        print("Buzzer stopped.")
        
        # Disable verbose logging
        set_arduino_verbose(False)
        set_arduino_log_level("NONE")
        
        print()
        print("BUZZER TEST COMPLETED")
        print()
        print("Did you hear the buzzer sound?")
        print("If NO, check the following:")
        
    except Exception as e:
        print(f"BUZZER TEST FAILED: {e}")
        print()
        print("Error occurred during buzzer test.")
    
    print()
    print("3. BUZZER TROUBLESHOOTING GUIDE")
    print("-" * 35)
    print()
    print("HARDWARE CHECKS:")
    print("1. BUZZER WIRING:")
    print("   - Positive (+) lead to Arduino digital pin (usually pin 8 or 9)")
    print("   - Negative (-) lead to Arduino GND")
    print("   - Check for loose connections")
    print("   - Ensure correct polarity")
    print()
    print("2. BUZZER TYPE:")
    print("   - Active buzzer: Makes sound when power applied")
    print("   - Passive buzzer: Needs PWM signal to make sound")
    print("   - Test buzzer with 5V directly to see if it works")
    print()
    print("3. ARDUINO PIN:")
    print("   - Check if pin is damaged (try different pin)")
    print("   - Verify pin number in Arduino code")
    print("   - Check for short circuits")
    print()
    
    print("SOFTWARE CHECKS:")
    print("1. ARDUINO CODE:")
    print("   - Verify buzzer pin is defined correctly")
    print("   - Check if buzzer is initialized in setup()")
    print("   - Verify buzzer activation code")
    print()
    print("2. POWER:")
    print("   - Arduino should be powered via USB or external power")
    print("   - Buzzer may need more power than USB provides")
    print("   - Try external power supply for buzzer")
    print()
    
    print("4. MANUAL TESTING")
    print("-" * 35)
    print("To test buzzer manually:")
    print("1. Connect buzzer positive to Arduino Pin 8")
    print("2. Connect buzzer negative to Arduino GND")
    print("3. Upload this test code to Arduino:")
    print()
    print("void setup() {")
    print("  pinMode(8, OUTPUT);")
    print("}")
    print()
    print("void loop() {")
    print("  digitalWrite(8, HIGH);")
    print("  delay(1000);")
    print("  digitalWrite(8, LOW);")
    print("  delay(1000);")
    print("}")
    print()
    print("4. Buzzer should beep every 2 seconds")
    print()
    
    print("5. COMMON ISSUES & SOLUTIONS")
    print("-" * 35)
    print("❌ No sound at all:")
    print("   - Check buzzer is not damaged")
    print("   - Try different buzzer")
    print("   - Check Arduino power supply")
    print()
    print("❌ Weak sound:")
    print("   - Use external power supply")
    print("   - Check buzzer voltage requirements")
    print("   - Try active buzzer instead of passive")
    print()
    print("❌ Intermittent sound:")
    print("   - Check loose connections")
    print("   - Replace wiring")
    print("   - Check for electrical interference")

if __name__ == "__main__":
    main()
