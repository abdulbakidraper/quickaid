#!/usr/bin/env python3
"""
Add missing columns to database tables
- Add arduino_button column to rooms table
- Add popup_time column to emergencies table
"""

from db_connect import get_db_connection

def add_missing_columns():
    """Add missing columns to database tables"""
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        print("Adding missing columns to database...")

        # Add arduino_button column to rooms table
        try:
            cur.execute("""
                ALTER TABLE rooms
                ADD COLUMN arduino_button VARCHAR(20) AFTER status
            """)
            print("[OK] Added arduino_button column to rooms table")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("[OK] arduino_button column already exists in rooms table")
            else:
                print(f"[ERROR] Error adding arduino_button column: {e}")

        # Add popup_time column to emergencies table
        try:
            cur.execute("""
                ALTER TABLE emergencies
                ADD COLUMN popup_time TIMESTAMP NULL DEFAULT NULL AFTER created_at
            """)
            print("[OK] Added popup_time column to emergencies table")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("[OK] popup_time column already exists in emergencies table")
            else:
                print(f"[ERROR] Error adding popup_time column: {e}")

        # Add default_emergency_type column to users table
        try:
            cur.execute("""
                ALTER TABLE users
                ADD COLUMN default_emergency_type VARCHAR(50) DEFAULT 'General Emergency' AFTER role
            """)
            print("[OK] Added default_emergency_type column to users table")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("[OK] default_emergency_type column already exists in users table")
            else:
                print(f"[ERROR] Error adding default_emergency_type column: {e}")

        # Add user column to emergencies table
        try:
            cur.execute("""
                ALTER TABLE emergencies
                ADD COLUMN user VARCHAR(100) DEFAULT 'Unknown' AFTER type
            """)
            print("[OK] Added user column to emergencies table")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("[OK] user column already exists in emergencies table")
            else:
                print(f"[ERROR] Error adding user column: {e}")

        # Add selected_emergency_type column to users table
        try:
            cur.execute("""
                ALTER TABLE users
                ADD COLUMN selected_emergency_type VARCHAR(50) DEFAULT NULL AFTER default_emergency_type
            """)
            print("[OK] Added selected_emergency_type column to users table")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("[OK] selected_emergency_type column already exists in users table")
            else:
                print(f"[ERROR] Error adding selected_emergency_type column: {e}")

        # Add feedback column to emergencies table
        try:
            cur.execute("""
                ALTER TABLE emergencies
                ADD COLUMN feedback TEXT NULL AFTER user
            """)
            print("[OK] Added feedback column to emergencies table")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("[OK] feedback column already exists in emergencies table")
            else:
                print(f"[ERROR] Error adding feedback column: {e}")

        conn.commit()
        print("\nDatabase schema update completed successfully!")

    except Exception as e:
        print(f"Error updating database schema: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    add_missing_columns()
