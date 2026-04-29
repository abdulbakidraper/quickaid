#!/usr/bin/env python3
"""
Debug duplicate time display in emergency popup
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    print("DEBUGGING DUPLICATE POPUP TIME")
    print("=" * 35)
    print()
    print("This will help identify the source of duplicate time display")
    print()
    
    print("POSSIBLE CAUSES OF DUPLICATE TIME:")
    print("1. Multiple time elements in popup HTML")
    print("2. JavaScript updating time multiple times")
    print("3. CSS creating duplicate visual elements")
    print("4. Multiple popup instances")
    print("5. Time display in different sections")
    print()
    
    print("DEBUGGING STEPS:")
    print("1. Check popup HTML for multiple time elements")
    print("2. Look for duplicate JavaScript time updates")
    print("3. Check if popup appears multiple times")
    print("4. Verify CSS for duplicate styling")
    print()
    
    print("BROWSER CONSOLE CHECK:")
    print("1. Open browser console (F12)")
    print("2. Trigger emergency popup")
    print("3. Look for:")
    print("   - Multiple 'Popup final time display' messages")
    print("   - Multiple 'Ticking time updated' messages")
    print("   - Multiple popup elements in DOM")
    print()
    
    print("MANUAL CHECK:")
    print("1. Right-click on popup time and 'Inspect Element'")
    print("2. See if there are multiple time elements")
    print("3. Check if same time appears in different locations")
    print()
    
    print("COMMON FIXES:")
    print("1. Remove duplicate time elements")
    print("2. Stop multiple JavaScript updates")
    print("3. Ensure single popup instance")
    print("4. Fix CSS duplication issues")

if __name__ == "__main__":
    main()
