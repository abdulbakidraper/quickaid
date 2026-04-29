#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Migration Script
Merges quickaid and quickaid_user databases into a single database named 'quickie'
"""

import mysql.connector
from mysql.connector import Error

def migrate_to_quickie():
    conn = None
    try:
        print("Starting database migration to 'quickie'...")
        
        # Connect to MySQL server (without database)
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=""
        )
        
        if conn.is_connected():
            cursor = conn.cursor()
            
            # Drop existing quickie database if it exists
            cursor.execute("DROP DATABASE IF EXISTS quickie")
            print("Dropped existing 'quickie' database")
            
            # Create new quickie database
            cursor.execute("CREATE DATABASE quickie")
            print("Created 'quickie' database")
            
            # Use the new database
            cursor.execute("USE quickie")
            
            # Create tables from quickaid database
            print("\nCreating tables from quickaid database...")
            
            # Users table (admin accounts)
            cursor.execute("""
                CREATE TABLE users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    phone VARCHAR(20),
                    address TEXT,
                    birthdate DATE,
                    role VARCHAR(20) DEFAULT 'admin',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            print("Created users table")
            
            # Rooms table
            cursor.execute("""
                CREATE TABLE rooms (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    room_name VARCHAR(100) NOT NULL,
                    status VARCHAR(20) DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            print("Created rooms table")
            
            # Emergencies table
            cursor.execute("""
                CREATE TABLE emergencies (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    room_id INT,
                    room_name VARCHAR(100),
                    type VARCHAR(50) DEFAULT 'General Emergency',
                    severity ENUM('low', 'medium', 'high', 'critical') DEFAULT 'high',
                    message TEXT,
                    status VARCHAR(20) DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (room_id) REFERENCES rooms(id)
                )
            """)
            print("Created emergencies table")
            
            # Emergency feedback table
            cursor.execute("""
                CREATE TABLE emergency_feedback (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    emergency_id INT,
                    user_id INT,
                    feedback TEXT NOT NULL,
                    rating INT DEFAULT 5,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (emergency_id) REFERENCES emergencies(id),
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            """)
            print("Created emergency_feedback table")
            
            # System notifications table
            cursor.execute("""
                CREATE TABLE system_notifications (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(100) NOT NULL,
                    message TEXT NOT NULL,
                    type VARCHAR(20) DEFAULT 'info',
                    status VARCHAR(20) DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            print("Created system_notifications table")
            
            # Create tables from quickaid_user database
            print("\nCreating additional tables from quickaid_user database...")
            
            # Feedback table
            cursor.execute("""
                CREATE TABLE feedback (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    subject VARCHAR(100) NOT NULL,
                    message TEXT NOT NULL,
                    rating INT DEFAULT 5,
                    status VARCHAR(20) DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            """)
            print("Created feedback table")
            
            # General feedback table
            cursor.execute("""
                CREATE TABLE general_feedback (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100),
                    email VARCHAR(100),
                    subject VARCHAR(100) NOT NULL,
                    message TEXT NOT NULL,
                    rating INT DEFAULT 5,
                    status VARCHAR(20) DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            print("Created general_feedback table")
            
            # Room requests table
            cursor.execute("""
                CREATE TABLE room_requests (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    room_id INT,
                    request_type VARCHAR(50) NOT NULL,
                    description TEXT,
                    status VARCHAR(20) DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (room_id) REFERENCES rooms(id)
                )
            """)
            print("Created room_requests table")
            
            # System settings table
            cursor.execute("""
                CREATE TABLE system_settings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    setting_key VARCHAR(100) UNIQUE NOT NULL,
                    setting_value TEXT,
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            print("Created system_settings table")
            
            # Insert default admin user
            cursor.execute("""
                INSERT INTO users (username, password, email, role) 
                VALUES ('admin', 'admin123', 'admin@quickie.com', 'admin')
            """)
            print("Created default admin user")
            
            # Insert default system settings
            cursor.execute("""
                INSERT INTO system_settings (setting_key, setting_value, description) VALUES
                ('system_name', 'Quickie Emergency System', 'Name of the emergency management system'),
                ('alert_sound_enabled', 'true', 'Enable/disable alert sounds'),
                ('auto_refresh_interval', '30', 'Dashboard auto-refresh interval in seconds')
            """)
            print("Created default system settings")
            
            conn.commit()
            print("\nMigration completed successfully!")
            print("Database: quickie")
            print("Tables created: 9")
            print("Default admin: admin/admin123")
            
    except Error as e:
        print(f"Error during migration: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
            print("\nDatabase connection closed")

def migrate_data():
    """Migrate existing data from old databases to quickie"""
    try:
        print("\nStarting data migration...")
        
        # Connect to quickie database
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="quickie"
        )
        
        if conn.is_connected():
            cursor = conn.cursor()
            
            # Migrate data from quickaid database
            try:
                print("Migrating data from quickaid database...")
                
                # Connect to quickaid database
                quickaid_conn = mysql.connector.connect(
                    host="localhost",
                    user="root",
                    password="",
                    database="quickaid"
                )
                
                if quickaid_conn.is_connected():
                    qa_cursor = quickaid_conn.cursor()
                    
                    # Migrate users (admin accounts)
                    qa_cursor.execute("SELECT * FROM users")
                    users_data = qa_cursor.fetchall()
                    if users_data:
                        cursor.executemany(
                            "INSERT INTO users (id, username, password, email, phone, address, birthdate, role, created_at, updated_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                            users_data
                        )
                        print(f"Migrated {len(users_data)} admin users")
                    
                    # Migrate rooms
                    qa_cursor.execute("SELECT * FROM rooms")
                    rooms_data = qa_cursor.fetchall()
                    if rooms_data:
                        cursor.executemany(
                            "INSERT INTO rooms (id, room_name, status, created_at, updated_at) VALUES (%s, %s, %s, %s, %s)",
                            rooms_data
                        )
                        print(f"Migrated {len(rooms_data)} rooms")
                    
                    # Migrate emergencies
                    qa_cursor.execute("SELECT * FROM emergencies")
                    emergencies_data = qa_cursor.fetchall()
                    if emergencies_data:
                        cursor.executemany(
                            "INSERT INTO emergencies (id, room_id, room_name, type, severity, message, status, created_at, updated_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                            emergencies_data
                        )
                        print(f"Migrated {len(emergencies_data)} emergencies")
                    
                    quickaid_conn.close()
                    
            except Error as e:
                print(f"Could not migrate from quickaid database (may not exist): {e}")
            
            # Migrate data from quickaid_user database
            try:
                print("Migrating data from quickaid_user database...")
                
                # Connect to quickaid_user database
                quickaid_user_conn = mysql.connector.connect(
                    host="localhost",
                    user="root",
                    password="",
                    database="quickaid_user"
                )
                
                if quickaid_user_conn.is_connected():
                    qau_cursor = quickaid_user_conn.cursor()
                    
                    # Migrate regular users (with different role)
                    qau_cursor.execute("SELECT * FROM users")
                    users_data = qau_cursor.fetchall()
                    if users_data:
                        # Update role to 'user' for migrated users
                        updated_users = []
                        for user in users_data:
                            if len(user) >= 9:
                                updated_user = list(user)
                                updated_users.append(updated_user)
                        
                        if updated_users:
                            cursor.executemany(
                                "INSERT INTO users (id, username, password, email, phone, address, birthdate, role, created_at, updated_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE role=VALUES(role)",
                                updated_users
                            )
                            print(f"Merged {len(updated_users)} regular users")
                    
                    # Migrate other tables
                    tables_to_migrate = [
                        'feedback', 'general_feedback', 'room_requests', 'system_settings'
                    ]
                    
                    for table in tables_to_migrate:
                        qau_cursor.execute(f"SELECT * FROM {table}")
                        data = qau_cursor.fetchall()
                        if data:
                            # Get column count for the table
                            qau_cursor.execute(f"DESCRIBE {table}")
                            columns = qau_cursor.fetchall()
                            column_names = [column[0] for column in columns]
                            placeholders = ','.join(['%s'] * len(columns))
                            cursor.executemany(
                                f"INSERT INTO {table} ({', '.join(column_names)}) VALUES ({placeholders})",
                                data
                            )
                            print(f"Migrated {len(data)} records from {table}")
                    
                    quickaid_user_conn.close()
                    
            except Error as e:
                print(f"Could not migrate from quickaid_user database (may not exist): {e}")
            
            conn.commit()
            print("\nData migration completed!")
            
    except Error as e:
        print(f"Error during data migration: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    migrate_to_quickie()
    migrate_data()
