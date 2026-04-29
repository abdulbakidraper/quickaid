#!/usr/bin/env python3
"""
Test public emergencies API
Debug the 500 error
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app

def main():
    print("Testing public emergencies API...")
    print("=" * 35)
    
    with app.test_client() as client:
        response = client.get('/public_emergencies')
        
        print(f"Status Code: {response.status_code}")
        print(f"Content Type: {response.content_type}")
        
        if response.status_code == 200:
            data = response.get_json()
            print("API Response:")
            print(f"  Emergencies count: {len(data.get('emergencies', []))}")
            if data.get('emergencies'):
                first_emergency = data['emergencies'][0]
                print(f"  First emergency keys: {list(first_emergency.keys())}")
        else:
            print("Error Response:")
            print(response.get_data(as_text=True))

if __name__ == "__main__":
    main()
