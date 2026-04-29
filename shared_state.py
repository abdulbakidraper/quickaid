"""Shared state management for QuickAid emergency type"""

# Global variable to store selected emergency type
_selected_emergency_type = None

def get_selected_emergency_type():
    """Get the currently selected emergency type"""
    global _selected_emergency_type
    return _selected_emergency_type

def set_selected_emergency_type(emergency_type):
    """Set the selected emergency type"""
    global _selected_emergency_type
    _selected_emergency_type = emergency_type
    print(f"[SHARED STATE] Emergency type set to: {emergency_type}")
    return _selected_emergency_type

def clear_selected_emergency_type():
    """Clear the selected emergency type"""
    global _selected_emergency_type
    _selected_emergency_type = None
    print("[SHARED STATE] Emergency type cleared")
