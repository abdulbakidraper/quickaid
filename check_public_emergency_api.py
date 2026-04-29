#!/usr/bin/env python3
"""
Check Public Emergency API Response
Test the new /public_emergencies endpoint
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
import json

def main():
    print("Checking Public Emergency API Response")
    print("=" * 40)
    print()
    
    with app.test_client() as client:
        response = client.get('/public_emergencies')
        
        print(f"Status Code: {response.status_code}")
        print(f"Content Type: {response.content_type}")
        print()
        
        try:
            data = response.get_json()
            print("Response Data:")
            print(json.dumps(data, indent=2, default=str))
            print()
            
            print("Data Analysis:")
            print(f"Type: {type(data)}")
            if isinstance(data, dict):
                print(f"Keys: {list(data.keys())}")
                if 'emergencies' in data:
                    emergencies = data['emergencies']
                    print(f"Emergencies count: {len(emergencies)}")
                    if emergencies:
                        print(f"First emergency: {emergencies[0]}")
            
        except Exception as e:
            print(f"Error parsing JSON: {e}")
            print("Raw Response:")
            print(response.get_data(as_text=True))

if __name__ == "__main__":
    main()
