#!/usr/bin/env python3
"""
Check Emergency API Response
See what data structure the /get_emergencies endpoint returns
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
import json

def main():
    print("Checking Emergency API Response Structure")
    print("=" * 45)
    print()
    
    with app.test_client() as client:
        response = client.get('/get_emergencies')
        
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
                for key, value in data.items():
                    print(f"  {key}: {type(value)} - {len(value) if hasattr(value, '__len__') else 'N/A'} items")
            elif isinstance(data, list):
                print(f"Length: {len(data)}")
                if data:
                    print(f"First item keys: {list(data[0].keys()) if isinstance(data[0], dict) else 'Not a dict'}")
            
        except Exception as e:
            print(f"Error parsing JSON: {e}")
            print("Raw Response:")
            print(response.get_data(as_text=True))

if __name__ == "__main__":
    main()
