#!/usr/bin/env python3
"""
Arduino Upload Preparation Tool
Prepares system for Arduino IDE upload by releasing COM7
"""

import subprocess
import time
import sys

def main():
    print("Arduino Upload Preparation Tool")
    print("=" * 40)
    print("This tool will release COM7 for Arduino IDE upload")
    print()
    
    # Import Arduino manager functions
    try:
        from arduino_manager import prepare_for_upload, reconnect_after_upload
    except ImportError as e:
        print(f"[ERROR] Cannot import arduino_manager: {e}")
        return
    
    # Step 1: Prepare for upload
    print("=== STEP 1: Prepare for Upload ===")
    if prepare_for_upload():
        print("[SUCCESS] COM7 released for upload")
    else:
        print("[ERROR] Failed to release COM7")
        return
    
    # Step 2: Instructions
    print("\n=== STEP 2: Upload Instructions ===")
    print("1. Open Arduino IDE")
    print("2. Go to Tools -> Port -> Select COM7")
    print("3. Open your sketch (.ino file)")
    print("4. Click Upload button")
    print("5. Wait for upload to complete")
    print()
    print("IMPORTANT: Do NOT run this tool while uploading!")
    
    # Step 3: Ask for reconnection
    print("\n=== STEP 3: Post-Upload Options ===")
    print("After upload is complete, you can:")
    print("1. Run this tool again to reconnect QuickAid system")
    print("2. Or restart your QuickAid application")
    print()
    
    response = input("Reconnect QuickAid system now? (y/n): ")
    if response.lower() == 'y':
        print("\n=== RECONNECTING ===")
        if reconnect_after_upload():
            print("[SUCCESS] QuickAid system reconnected")
        else:
            print("[INFO] QuickAid system will reconnect automatically")
    
    print("\n[INFO] Your Arduino is ready for upload!")

if __name__ == "__main__":
    main()
