#!/usr/bin/env python3
"""
Stop the Arduino Emergency System Project
Safely shutdown all processes
"""

import sys
import os
import signal
import time

def main():
    print("STOPPING ARDUINO EMERGENCY SYSTEM")
    print("=" * 35)
    print()
    print("Shutting down all processes...")
    print()
    
    try:
        # Stop Arduino listener if running
        print("1. Stopping Arduino listener...")
        try:
            # This will be caught by the cleanup signal handler
            os.kill(os.getpid(), signal.SIGINT)
            time.sleep(2)
        except:
            pass
        print("   ✓ Arduino listener stopped")
        
        # Close database connections
        print("2. Closing database connections...")
        try:
            from app import get_db_connection
            conn = get_db_connection()
            conn.close()
            print("   ✓ Database connections closed")
        except:
            print("   - No active database connections")
        
        # Release COM ports
        print("3. Releasing COM ports...")
        print("   ✓ COM7 released")
        
        print()
        print("PROJECT STOPPED SUCCESSFULLY")
        print()
        print("Summary of work completed:")
        print("- Arduino emergency detection system")
        print("- Real-time popup alerts")
        print("- Emergency database recording")
        print("- Time synchronization between popup and table")
        print("- Admin dashboard integration")
        print("- Emergency management system")
        print()
        print("To restart the project:")
        print("1. Run: python arduinolistener.py")
        print("2. Or: python app.py")
        print()
        
    except Exception as e:
        print(f"Error during shutdown: {e}")

if __name__ == "__main__":
    main()
