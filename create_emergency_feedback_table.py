"""
Create emergency_feedback table if it doesn't exist
"""
import mysql.connector
from mysql.connector import Error

def create_emergency_feedback_table():
    """Create emergency_feedback table in quickie database"""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="quickie",
            port=3306
        )
        cur = conn.cursor()
        
        # Check if table exists
        cur.execute("""
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = 'quickie'
            AND table_name = 'emergency_feedback'
        """)
        table_exists = cur.fetchone()[0]
        
        if table_exists > 0:
            print("emergency_feedback table already exists")
            conn.close()
            return True
        
        # Create table
        print("Creating emergency_feedback table...")
        cur.execute("""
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
        
        conn.commit()
        print("emergency_feedback table created successfully")
        conn.close()
        return True
        
    except Error as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    create_emergency_feedback_table()
