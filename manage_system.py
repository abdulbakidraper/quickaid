#!/usr/bin/env python3
"""
QuickAid System Manager
Usage: python manage_system.py [start|stop|restart|status]
"""

import subprocess
import sys
import time
import os

def start_system():
    """Start the Flask application and Arduino listener"""
    print("🚀 Starting QuickAid System...")
    
    # Start Flask app
    try:
        subprocess.Popen([sys.executable, 'app.py'], 
                        creationflags=subprocess.CREATE_NEW_CONSOLE)
        print("✅ Flask server started at http://127.0.0.1:5000")
    except Exception as e:
        print(f"❌ Error starting Flask: {e}")
    
    time.sleep(2)
    print("\n🎉 System is running!")
    print("📱 Open browser: http://127.0.0.1:5000")

def stop_system():
    """Stop all QuickAid processes"""
    print("🛑 Stopping QuickAid System...")
    
    # Kill Python processes running app.py or arduino_listener.py
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                      capture_output=True)
        print("✅ Stopped Python processes")
    except:
        pass
    
    print("🛑 System stopped")

def get_status():
    """Check if system is running"""
    try:
        result = subprocess.run(['tasklist'], capture_output=True, text=True)
        if 'python.exe' in result.stdout:
            print("✅ System is RUNNING")
            return True
        else:
            print("❌ System is NOT running")
            return False
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python manage_system.py [start|stop|restart|status]")
        return
    
    command = sys.argv[1].lower()
    
    if command == 'start':
        start_system()
    elif command == 'stop':
        stop_system()
    elif command == 'restart':
        stop_system()
        time.sleep(2)
        start_system()
    elif command == 'status':
        get_status()
    else:
        print(f"Unknown command: {command}")
        print("Usage: python manage_system.py [start|stop|restart|status]")

if __name__ == '__main__':
    main()
