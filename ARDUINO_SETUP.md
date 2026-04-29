# QuickAid Arduino Setup Guide

## Hardware Requirements
- Arduino Uno (or compatible)
- 3 Push Buttons
- 1 Buzzer (Piezo)
- Jumper wires
- USB cable

## Wiring Diagram
```
Buttons:
- Button 1 → Pin 2 (ROOM1)
- Button 2 → Pin 3 (ROOM2)  
- Button 3 → Pin 4 (ROOM3)

Buzzer:
- Positive → Pin 8
- Negative → GND
```

## Setup Steps

### 1. Upload Arduino Code
1. Open Arduino IDE
2. Open file: `arduino/quickaid_emergency.ino`
3. Select your board and port
4. Click Upload

### 2. Connect Hardware
- Connect buttons to pins 2, 3, 4
- Connect buzzer to pin 8
- Connect USB cable

### 3. Start QuickAid
```bash
python app.py
```

### 4. Test
- Press any button on Arduino
- Should see: "[ARDUINO] Emergency triggered from ROOM1"
- Buzzer should sound
- Emergency appears in QuickAid dashboard

## How It Works

### Button Press Flow:
1. User presses button (ROOM1/ROOM2/ROOM3)
2. Arduino sends room name to Python via Serial
3. Python receives and sends back "BUZZ" or "NOBUZZ"
4. Arduino buzzes if "BUZZ" received
5. Python records emergency in database
6. Dashboard shows emergency alert popup

### Serial Protocol:
- **Arduino → Python:** `ROOM1`, `ROOM2`, `ROOM3`
- **Python → Arduino:** `BUZZ` (sound alarm) or `NOBUZZ` (silent)
- **Ready Signal:** `ARDUINO_READY`

## Files Created
- `arduino/quickaid_emergency.ino` - Arduino sketch
- `arduino_manager.py` - Python communication module
- `test_arduino.py` - Test script

## Troubleshooting

### Arduino not found?
- Check COM port in Device Manager
- Try different USB cable
- Restart Arduino IDE

### No buzzer sound?
- Check buzzer wiring (pin 8)
- Check if alarm is enabled in settings

### No emergency recorded?
- Check database connection
- Check Serial monitor for errors
- Verify `start_arduino_listener()` is called

## Features
✅ 3 emergency buttons (ROOM1, ROOM2, ROOM3)
✅ Buzzer feedback (3 second beep)
✅ Real-time dashboard notifications
✅ Sound alarm integration
✅ Automatic database recording
