"""Arduino button to room mapping for QuickAid"""

# Global dictionary to store button-to-room mappings
_button_room_mappings = {}

def set_room_for_arduino_button(button_id, room_name):
    """Map an Arduino button ID to a room name"""
    global _button_room_mappings
    _button_room_mappings[button_id] = room_name
    print(f"[ROOM MAPPING] Button {button_id} mapped to {room_name}")
    return True

def get_room_for_arduino_button(button_id):
    """Get the room name for a given Arduino button ID"""
    global _button_room_mappings
    return _button_room_mappings.get(button_id)

def get_all_mappings():
    """Get all button-to-room mappings"""
    global _button_room_mappings
    return _button_room_mappings.copy()

def clear_mapping(button_id):
    """Remove a button-to-room mapping"""
    global _button_room_mappings
    if button_id in _button_room_mappings:
        del _button_room_mappings[button_id]
        print(f"[ROOM MAPPING] Button {button_id} mapping cleared")
        return True
    return False
