"""Arduino buzzer management for QuickAid"""
import serial
import serial.tools.list_ports
import threading
import time
import os
import sys

# Global variables
arduino_serial = None
serial_lock = threading.Lock()  # Lock for thread-safe serial access
alarm_enabled = True
alarm_lock = threading.Lock()  # Lock for thread-safe alarm state access
listener_thread = None
connection_retry_count = 0
max_retry_attempts = 3  # Enable retry attempts for automatic connection
retry_delay = 2  # seconds
port_monitor_thread = None
monitor_active = False

# Logging configuration - PERMANENTLY SILENT
arduino_verbose = False  # Permanently disabled
arduino_log_level = "NONE"  # No Arduino output at all

def arduino_log(message, level="INFO"):
    """"Log Arduino messages with level control"""
    # Completely suppress all Arduino output
    if arduino_verbose and arduino_log_level != "NONE" and level == "ERROR":
        print(f"[ARDUINO] {message}")
    # No other output will be shown

def set_arduino_verbose(verbose=True):
    """"Set Arduino logging verbosity"""
    global arduino_verbose
    arduino_verbose = verbose
    print(f"[ARDUINO] Verbose logging: {'ON' if verbose else 'OFF'}")

def set_arduino_log_level(level="INFO"):
    """"Set Arduino log level"""
    global arduino_log_level
    arduino_log_level = level
    print(f"[ARDUINO] Log level set to: {level}")

def find_arduino_port():
    """Find the Arduino COM port automatically"""
    arduino_log("Scanning for Arduino ports...")
    
    ports = list(serial.tools.list_ports.comports())
    
    # First try to find Arduino by description
    for port in ports:
        if 'Arduino' in port.description or 'CH340' in port.description or 'USB-SERIAL' in port.description:
            arduino_log(f"Found Arduino: {port.device} - {port.description}")
            return port.device
    
    # If no Arduino found, list all available ports for debugging
    arduino_log("No Arduino found by description. Available ports:", "DEBUG")
    for port in ports:
        arduino_log(f"  {port.device}: {port.description}", "DEBUG")
    
    # Fallback - try common ports
    arduino_log("Trying common Arduino ports...", "DEBUG")
    for port_name in ['COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8']:
        try:
            test_serial = serial.Serial(port_name, 9600, timeout=1)
            test_serial.close()
            arduino_log(f"Port {port_name} is accessible")
            return port_name
        except PermissionError:
            arduino_log(f"Port {port_name} exists but access denied")
            continue
        except Exception as e:
            arduino_log(f"Cannot connect to {port_name}: {e}")
            continue
    
    arduino_log("No Arduino ports found or accessible")
    return None

def force_release_port(port):
    """Force release a port using multiple methods (silent operation)"""
    global arduino_serial

    try:
        # Method 1: Close existing connection
        if arduino_serial and arduino_serial.is_open:
            arduino_serial.close()

        # Method 2: Try to open and close quickly
        try:
            test_ser = serial.Serial(port, 9600, timeout=0.1)
            test_ser.close()
        except:
            pass

        # Method 3: Reset global variable
        arduino_serial = None

        # Method 4: Wait for port to release
        import time
        time.sleep(2)

        return True

    except Exception as e:
        arduino_log(f"Force release failed: {e}", "ERROR")
        return False

def monitor_port_availability(target_port=None):
    """Monitor port availability and connect when available"""
    global monitor_active, arduino_serial
    
    if not target_port:
        target_port = find_arduino_port()
        if not target_port:
            print("[ARDUINO] No Arduino port found to monitor")
            return
    
    monitor_active = True
    print(f"[ARDUINO] Starting port monitor for {target_port}")
    print(f"[ARDUINO] Will check every 5 seconds - monitoring quietly...")
    
    consecutive_failures = 0
    
    while monitor_active:
        try:
            # Check if port is available
            test_ser = serial.Serial(target_port, 9600, timeout=1)
            test_ser.close()
            
            # Port is available, try to connect
            print(f"\n[ARDUINO] Port {target_port} is now available! Attempting connection...")
            
            if connect_to_arduino():
                print(f"[ARDUINO] Successfully connected to {target_port}!")
                monitor_active = False
                break
            else:
                print(f"[ARDUINO] Connection attempt failed, continuing to monitor...")
                consecutive_failures = 0
                
        except PermissionError:
            # Port still in use - don't spam errors
            consecutive_failures += 1
            if consecutive_failures == 1:
                print(f"[ARDUINO] Port {target_port} still in use (monitoring quietly...)")
            elif consecutive_failures % 20 == 0:  # Every 100 seconds
                print(f"[ARDUINO] Still monitoring {target_port}... ({consecutive_failures} checks)")
                
        except Exception as e:
            print(f"[ARDUINO] Monitor error: {e}")
            consecutive_failures += 1
        
        # Wait before next check
        time.sleep(5)
    
    print("[ARDUINO] Port monitoring stopped")

def start_port_monitor():
    """Start port monitoring in background thread"""
    global port_monitor_thread
    
    if port_monitor_thread is None or not port_monitor_thread.is_alive():
        port_monitor_thread = threading.Thread(target=monitor_port_availability, daemon=True)
        port_monitor_thread.start()
        arduino_log("Port monitoring started")
    else:
        arduino_log("Port monitoring already running")

def stop_port_monitor():
    """Stop port monitoring"""
    global monitor_active
    monitor_active = False
    arduino_log("Port monitoring stopped")

def release_port_for_upload():
    """Release Arduino port for IDE upload"""
    global arduino_serial, monitor_active
    
    print("[UPLOAD] Releasing COM7 for Arduino IDE upload...")
    
    try:
        # Stop monitoring
        monitor_active = False
        
        # Close Arduino connection
        if arduino_serial and arduino_serial.is_open:
            arduino_serial.close()
            print("[UPLOAD] Arduino connection closed")
        
        arduino_serial = None
        
        # Wait for port to fully release
        import time
        time.sleep(3)
        
        print("[UPLOAD] COM7 released for upload")
        print("[UPLOAD] You can now upload from Arduino IDE")
        return True
        
    except Exception as e:
        print(f"[UPLOAD] Error releasing port: {e}")
        return False

def prepare_for_upload():
    """Prepare system for Arduino IDE upload"""
    print("[UPLOAD] Preparing for Arduino upload...")
    
    # Kill Arduino IDE processes
    try:
        import subprocess
        subprocess.run(['taskkill', '/F', '/IM', 'arduino.exe'], 
                      capture_output=True, shell=True)
        subprocess.run(['taskkill', '/F', '/IM', 'java.exe'], 
                      capture_output=True, shell=True)
        print("[UPLOAD] Arduino IDE processes closed")
    except:
        pass
    
    # Release port
    return release_port_for_upload()

def reconnect_after_upload():
    """Reconnect Arduino system after upload is complete"""
    print("[UPLOAD] Reconnecting Arduino system after upload...")
    
    # Wait a moment for upload to complete
    import time
    time.sleep(5)
    
    # Reconnect
    if connect_to_arduino():
        print("[UPLOAD] Arduino system reconnected successfully")
        return True
    else:
        print("[UPLOAD] Failed to reconnect - starting monitor")
        start_port_monitor()
        return False

def connect_to_arduino(retry_count=0):
    """Connect to Arduino and return serial object with retry mechanism"""
    global arduino_serial, connection_retry_count, max_retry_attempts
    
    # Check if already connected
    if arduino_serial and arduino_serial.is_open:
        arduino_log(f"Already connected to {arduino_serial.port}")
        return arduino_serial
    
    port = find_arduino_port()
    if not port:
        arduino_log("No Arduino found on any COM port")
        arduino_log("Troubleshooting tips:", "DEBUG")
        arduino_log("  1. Make sure Arduino is connected via USB", "DEBUG")
        arduino_log("  2. Check if Arduino IDE is using the port (close Serial Monitor)", "DEBUG")
        arduino_log("  3. Try unplugging and reconnecting the Arduino", "DEBUG")
        arduino_log("  4. Check Device Manager for COM port conflicts", "DEBUG")
        print("[ARDUINO] No Arduino found - starting port monitor for auto-connect when plugged in")
        start_port_monitor()
        return None

    # Don't force release port on every attempt - only on permission errors
    # This prevents spamming force release messages

    try:
        arduino_serial = serial.Serial(port, 9600, timeout=1)
        time.sleep(2)  # Wait for Arduino to reset
        arduino_log(f"Connected to {port}")
        connection_retry_count = 0  # Reset retry count on success
        
        # Stop any active monitoring since we're connected
        stop_port_monitor()
        
        return arduino_serial
    except PermissionError as e:
        arduino_log(f"Permission denied for {port}: {e}", "ERROR")
        arduino_log(f"Port {port} is in use by another application", "ERROR")
        arduino_log("IMMEDIATE ACTIONS:", "ERROR")
        arduino_log("  1. Close Arduino IDE (especially Serial Monitor)", "ERROR")
        arduino_log("  2. Close any terminal programs using COM ports", "ERROR")
        arduino_log("  3. Unplug and reconnect Arduino USB cable", "ERROR")
        arduino_log("  4. Try running the application as Administrator", "ERROR")

        # Only force release on first permission error, not on retries
        if retry_count == 0:
            force_release_port(port)

        # Start port monitoring if max retries reached
        if retry_count >= max_retry_attempts - 1:
            arduino_log(f"Starting port monitor for {port} - will auto-connect when available", "WARNING")
            start_port_monitor()
            return None
        
        # Retry mechanism
        if retry_count < max_retry_attempts:
            arduino_log(f"Retrying in {retry_delay} seconds... (Attempt {retry_count + 1}/{max_retry_attempts})", "WARNING")
            time.sleep(retry_delay)
            return connect_to_arduino(retry_count + 1)
        else:
            arduino_log(f"Max retry attempts ({max_retry_attempts}) reached for {port}", "ERROR")
            return None
    except Exception as e:
        arduino_log(f"Failed to connect to {port}: {e}", "ERROR")
        
        # Retry for other exceptions
        if retry_count < max_retry_attempts:
            arduino_log(f"Retrying in {retry_delay} seconds... (Attempt {retry_count + 1}/{max_retry_attempts})", "WARNING")
            time.sleep(retry_delay)
            return connect_to_arduino(retry_count + 1)
        else:
            arduino_log(f"Max retry attempts ({max_retry_attempts}) reached for {port}", "ERROR")
            return None

def trigger_arduino_buzzer(room_name="Unknown Room"):
    """Trigger the Arduino buzzer for emergency with emergency pattern and 5 second duration"""
    global arduino_serial, alarm_enabled

    # Triple-check alarm is enabled before triggering
    current_state = is_alarm_enabled_backend()
    if not current_state:
        print(f"[ARDUINO] BLOCKED: Alarm is DISABLED - cannot trigger buzzer for {room_name}")
        # Also send DISABLE to Arduino to ensure it's in sync
        try:
            disable_arduino_alarm()
        except:
            pass
        return False

    # Use global connection with lock
    if arduino_serial:
        try:
            with serial_lock:
                arduino_serial.write(b"EMERGENCY:5000:1\n")
                arduino_serial.flush()
            print(f"[ARDUINO] Emergency buzzer triggered for {room_name} (5 seconds)")
            return True
        except Exception as e:
            print(f"[ARDUINO ERROR] Failed to trigger buzzer: {e}")
            return False
    else:
        print(f"[ARDUINO] Cannot trigger buzzer for {room_name} - no connection")
        return False

def stop_arduino_buzzer():
    """Stop the Arduino buzzer - uses global connection with lock"""
    global arduino_serial
    
    if arduino_serial:
        try:
            with serial_lock:
                arduino_serial.write(b"STOP\n")
                arduino_serial.flush()
            print("[ARDUINO] Buzzer stopped")
            return True
        except Exception as e:
            print(f"[ARDUINO ERROR] Failed to stop buzzer: {e}")
            return False
    else:
        print("[ARDUINO] Cannot stop buzzer - no connection")
        return False

def disable_arduino_alarm():
    """Send DISABLE command to Arduino to block all alarms and buttons - FAST"""
    global arduino_serial
    
    # Use existing global connection with lock
    if arduino_serial:
        try:
            with serial_lock:
                arduino_serial.write(b"DISABLE\n")
                arduino_serial.flush()
            print("[ARDUINO] DISABLE sent via existing connection")
            return True
        except Exception as e:
            print(f"[ARDUINO] Failed to send DISABLE: {e}")
            return False
    else:
        print("[ARDUINO] No serial connection - cannot send DISABLE")
        return False

def enable_arduino_alarm():
    """Send ENABLE command to Arduino to re-enable alarm system - FAST"""
    global arduino_serial
    
    # Use existing global connection with lock
    if arduino_serial:
        try:
            with serial_lock:
                arduino_serial.write(b"ENABLE\n")
                arduino_serial.flush()
            print("[ARDUINO] ENABLE sent via existing connection")
            return True
        except Exception as e:
            print(f"[ARDUINO] Failed to send ENABLE: {e}")
            return False
    else:
        print("[ARDUINO] No serial connection - cannot send ENABLE")
        return False

def set_alarm_state(enabled):
    """Enable or disable alarm system - thread safe"""
    global alarm_enabled
    with alarm_lock:
        alarm_enabled = enabled
        print(f"[ARDUINO] Alarm system {'enabled' if enabled else 'disabled'} (thread-safe)")
        return alarm_enabled

def is_alarm_enabled_backend():
    """Check if alarm is enabled - thread safe"""
    with alarm_lock:
        return alarm_enabled

def cleanup_arduino_connection():
    """Clean up Arduino connection on application shutdown"""
    global arduino_serial, listener_thread, monitor_active, port_monitor_thread
    try:
        # Stop monitoring
        monitor_active = False
        
        if arduino_serial and arduino_serial.is_open:
            arduino_serial.close()
            print("[ARDUINO] Connection closed during cleanup")
        arduino_serial = None
        listener_thread = None
        port_monitor_thread = None
        print("[ARDUINO] Cleanup completed")
    except Exception as e:
        print(f"[ARDUINO] Error during cleanup: {e}")

def manual_port_recovery():
    """Manual port recovery tool for COM7"""
    print("[ARDUINO] Manual port recovery initiated...")
    
    # Stop monitoring
    stop_port_monitor()
    
    # Force release COM7 specifically
    port = "COM7"
    print(f"[ARDUINO] Attempting manual recovery for {port}...")
    
    # Multiple force release attempts
    for i in range(3):
        print(f"[ARDUINO] Recovery attempt {i+1}/3...")
        if force_release_port(port):
            # Try to connect immediately
            try:
                arduino_serial = serial.Serial(port, 9600, timeout=1)
                time.sleep(2)
                print(f"[ARDUINO] Manual recovery successful! Connected to {port}")
                return True
            except PermissionError:
                print(f"[ARDUINO] Port {port} still in use after force release")
            except Exception as e:
                print(f"[ARDUINO] Connection failed: {e}")
        
        time.sleep(1)
    
    print(f"[ARDUINO] Manual recovery failed for {port}")
    print("[ARDUINO] Please manually close Arduino IDE or unplug/reconnect Arduino")
    return False

def get_connection_status():
    """Get current Arduino connection status"""
    global arduino_serial
    if arduino_serial and arduino_serial.is_open:
        return {
            'connected': True,
            'port': arduino_serial.port,
            'alarm_enabled': alarm_enabled
        }
    else:
        return {
            'connected': False,
            'port': None,
            'alarm_enabled': alarm_enabled
        }

def start_arduino_listener(callback_function, should_buzz_callback=None):
    """Start a thread to listen for Arduino button presses with enhanced error handling
    
    Args:
        callback_function: Called when button is pressed with room name
        should_buzz_callback: Called to determine if buzzer should sound, returns True/False
    """
    global listener_thread, monitor_active
    
    # Stop any existing monitoring first
    monitor_active = False
    time.sleep(1)
    
    def listen():
            consecutive_failures = 0
            max_consecutive_failures = 5
            connection_established = False
            
            while True:
                try:
                    # Check if already connected
                    if arduino_serial and arduino_serial.is_open:
                        if not connection_established:
                            connection_established = True
                            consecutive_failures = 0
                            arduino_log("Connection established - monitoring for button presses")
                    else:
                        connection_established = False
                        
                        # Only try to connect if not already connected
                        if not connection_established and consecutive_failures < max_consecutive_failures:
                            ser = connect_to_arduino()
                            if ser:
                                connection_established = True
                                consecutive_failures = 0
                                arduino_log("Connection established - monitoring for button presses")
                        else:
                            consecutive_failures += 1
                            if consecutive_failures >= max_consecutive_failures:
                                arduino_log("Too many connection failures, starting port monitor for auto-connect", "WARNING")
                                print("[ARDUINO] Starting port monitor - will auto-connect when Arduino is plugged in")
                                start_port_monitor()
                                time.sleep(10)
                                consecutive_failures = 0
                    
                    # If connected, listen for data
                    if connection_established and arduino_serial and arduino_serial.is_open:
                        try:
                            line = arduino_serial.readline().decode().strip()
                            consecutive_failures = 0  # Reset on successful read
                            
                            # Handle ROOM1, ROOM2, ROOM3 button presses
                            if line in ["ROOM1", "ROOM2", "ROOM3"]:
                                room = line
                                arduino_log(f"Button pressed for {room}")
                                
                                # Check if alarm is enabled - use function to ensure current state
                                current_alarm_enabled = is_alarm_enabled_backend()
                                
                                # Check if we should buzz
                                should_buzz = True
                                if should_buzz_callback:
                                    should_buzz = should_buzz_callback(room)
                                
                                # Send response back to Arduino with emergency pattern
                                try:
                                    # Double-check alarm state before sending EMERGENCY
                                    if should_buzz and current_alarm_enabled and is_alarm_enabled_backend():
                                        # Send EMERGENCY pattern with 5 second duration
                                        with serial_lock:
                                            arduino_serial.write(b"EMERGENCY:5000:1\n")
                                            arduino_serial.flush()
                                        print(f"[ARDUINO DEBUG] Alarm ENABLED - Sending EMERGENCY to {room}")
                                    else:
                                        with serial_lock:
                                            arduino_serial.write(b"NOBUZZ\n")
                                            arduino_serial.flush()
                                        if not current_alarm_enabled or not is_alarm_enabled_backend():
                                            print(f"[ARDUINO DEBUG] Alarm DISABLED - Sending NOBUZZ to {room}")
                                        else:
                                            print(f"[ARDUINO DEBUG] Sending NOBUZZ to {room}")
                                except serial.SerialException as write_e:
                                    arduino_log(f"Failed to send response: {write_e}", "ERROR")
                                    connection_established = False  # Force reconnection
                                
                                # Trigger the callback only if alarm is enabled
                                if callback_function and current_alarm_enabled:
                                    callback_function(room)
                                elif callback_function:
                                    arduino_log(f"Skipping callback for {room} - alarm disabled")
                            # Handle ARDUINO_READY message
                            elif line == "ARDUINO_READY":
                                arduino_log("Arduino is ready and connected")
                            elif line:  # Non-empty line that we don't recognize
                                arduino_log(f"Unknown message: {line}", "DEBUG")
                        except serial.SerialException as e:
                            arduino_log(f"Serial error: {e}", "ERROR")
                            connection_established = False  # Force reconnection
                            consecutive_failures += 1
                    
                except Exception as e:
                    consecutive_failures += 1
                    arduino_log(f"Listener error: {e}", "ERROR")
                    connection_established = False
                
                time.sleep(0.05)
    
    if listener_thread is None or not listener_thread.is_alive():
        listener_thread = threading.Thread(target=listen, daemon=True)
        listener_thread.start()
        print("[ARDUINO] Listener thread started for ROOM1/ROOM2/ROOM3")
    else:
        print("[ARDUINO] Listener thread already running")
