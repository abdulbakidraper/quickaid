#!/usr/bin/env python3
"""
Windows-specific COM7 Port Release Tool
Uses Windows commands to identify and release COM7 port
"""

import subprocess
import sys
import time
import psutil

def is_admin():
    """Check if running as administrator"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def find_processes_using_com7():
    """Find processes that might be using COM7"""
    print("[WINDOWS] Checking for processes using COM7...")
    
    # Get list of running processes
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline'] or [])
            if any(keyword in cmdline.lower() for keyword in ['com7', 'arduino', 'serial', 'port']):
                processes.append(proc.info)
                print(f"[WINDOWS] Found potential process: {proc.info['name']} (PID: {proc.info['pid']})")
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    return processes

def kill_arduino_processes():
    """Kill Arduino-related processes"""
    print("[WINDOWS] Attempting to kill Arduino-related processes...")
    
    arduino_processes = [
        'arduino.exe',
        'arduino_debug.exe',
        'processing-app.exe',
        'java.exe'  # Arduino IDE uses Java
    ]
    
    killed = []
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if proc.info['name'].lower() in arduino_processes:
                print(f"[WINDOWS] Killing {proc.info['name']} (PID: {proc.info['pid']})")
                proc.kill()
                killed.append(proc.info['name'])
                time.sleep(1)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    return killed

def release_com7_windows():
    """Windows-specific COM7 release"""
    print("[WINDOWS] Attempting to release COM7 using Windows commands...")
    
    try:
        # Method 1: Use netstat to find connections
        print("[WINDOWS] Checking netstat for COM7 connections...")
        result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
        if 'COM7' in result.stdout:
            print("[WINDOWS] Found COM7 in netstat output")
        
        # Method 2: Use PowerShell to check port usage
        print("[WINDOWS] Checking PowerShell port usage...")
        ps_command = "Get-WmiObject Win32_SerialPort | Select-Object DeviceID"
        result = subprocess.run(['powershell', '-Command', ps_command], 
                              capture_output=True, text=True, shell=True)
        
        if 'COM7' in result.stdout:
            print("[WINDOWS] COM7 detected in system")
        
        # Method 3: Try to disable and re-enable the port (requires admin)
        if is_admin():
            print("[WINDOWS] Running as Administrator - attempting port reset...")
            # This would require more complex Windows API calls
            # For now, we'll just kill Arduino processes
            killed = kill_arduino_processes()
            if killed:
                print(f"[WINDOWS] Killed processes: {killed}")
                return True
        else:
            print("[WINDOWS] Not running as Administrator - limited options available")
            print("[WINDOWS] Please run this script as Administrator for better results")
        
        return False
        
    except Exception as e:
        print(f"[WINDOWS] Error during Windows port release: {e}")
        return False

def main():
    print("Windows COM7 Port Release Tool")
    print("=" * 40)
    
    # Check admin rights
    if is_admin():
        print("[WINDOWS] Running as Administrator")
    else:
        print("[WINDOWS] Running as regular user (limited functionality)")
        print("[WINDOWS] Consider running as Administrator for better results")
    
    print()
    
    # Find processes using COM7
    processes = find_processes_using_com7()
    
    if processes:
        print(f"\n[WINDOWS] Found {len(processes)} potential processes using COM7")
        response = input("Kill these processes? (y/n): ")
        if response.lower() == 'y':
            kill_arduino_processes()
    else:
        print("[WINDOWS] No obvious processes found using COM7")
    
    # Try Windows-specific release
    print("\n[WINDOWS] Attempting Windows-specific port release...")
    if release_com7_windows():
        print("[WINDOWS] Port release attempt completed")
        print("[WINDOWS] Try connecting to Arduino now")
    else:
        print("[WINDOWS] Port release completed with limited success")
        print("[WINDOWS] Manual intervention may still be required")
    
    print("\n[WINDOWS] Manual steps if still not working:")
    print("1. Close Arduino IDE completely")
    print("2. Close Serial Monitor if open")
    print("3. Unplug Arduino USB cable")
    print("4. Wait 5 seconds")
    print("5. Replug Arduino USB cable")
    print("6. Try connecting again")

if __name__ == "__main__":
    import ctypes
    main()
