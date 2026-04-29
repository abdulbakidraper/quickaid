"""Test script to check COM port availability and Arduino connection"""
import serial
import serial.tools.list_ports
import sys

def list_all_ports():
    """List all available COM ports"""
    print("=== Available COM Ports ===")
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        print("No COM ports found")
        return []
    
    for i, port in enumerate(ports, 1):
        print(f"{i}. {port.device} - {port.description}")
        print(f"   Manufacturer: {port.manufacturer}")
        print(f"   Product ID: {port.pid}, Vendor ID: {port.vid}")
        print()
    
    return [port.device for port in ports]

def test_port_access(port_name):
    """Test if we can access a specific port"""
    print(f"=== Testing {port_name} ===")
    try:
        ser = serial.Serial(port_name, 9600, timeout=2)
        print(f"[OK] Successfully opened {port_name}")
        ser.close()
        print(f"[OK] Successfully closed {port_name}")
        return True
    except PermissionError as e:
        print(f"[ERROR] Permission denied: {e}")
        print(f"  Port is in use by another application")
        return False
    except serial.SerialException as e:
        print(f"[ERROR] Serial error: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        return False

def main():
    print("Arduino COM Port Diagnostic Tool")
    print("=" * 40)
    
    # List all ports
    available_ports = list_all_ports()
    
    # Test specific ports
    test_ports = ['COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8']
    
    print("\n=== Testing Common Arduino Ports ===")
    for port in test_ports:
        test_port_access(port)
        print()
    
    # Test available ports
    if available_ports:
        print("=== Testing Detected Ports ===")
        for port in available_ports:
            test_port_access(port)
            print()
    
    print("\n=== Troubleshooting Tips ===")
    print("1. Close Arduino IDE and Serial Monitor")
    print("2. Check Device Manager for port conflicts")
    print("3. Try unplugging and reconnecting Arduino")
    print("4. Run as Administrator if permission issues persist")
    print("5. Check if another application is using the port")

if __name__ == "__main__":
    main()
