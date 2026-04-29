#!/usr/bin/env python3
"""
Show database contents
"""

from db_connect import get_db_connection, get_user_db_connection

def show_databases():
    print("=" * 60)
    print("QUICKAID DATABASE (Admin System)")
    print("=" * 60)
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Show users
        print("\n👥 Users (Admin accounts):")
        cur.execute("SELECT id, username, email, role FROM users ORDER BY id")
        users = cur.fetchall()
        if users:
            for u in users:
                role_icon = "👑" if u['role'] == 'admin' else "👤"
                print(f"  {role_icon} ID:{u['id']} | {u['username']} | {u['email']} | {u['role']}")
        else:
            print("  No users found")
        
        # Show rooms
        print("\n🏥 Rooms:")
        cur.execute("SELECT id, room_name, status FROM rooms ORDER BY id")
        rooms = cur.fetchall()
        if rooms:
            for r in rooms:
                print(f"  🏠 ID:{r['id']} | {r['room_name']} | {r['status']}")
        else:
            print("  No rooms found")
        
        # Show emergencies
        print("\n🚨 Recent Emergencies:")
        cur.execute("""
            SELECT e.id, r.room_name, e.status, e.created_at 
            FROM emergencies e 
            JOIN rooms r ON e.room_id = r.id 
            ORDER BY e.id DESC LIMIT 5
        """)
        emergencies = cur.fetchall()
        if emergencies:
            for e in emergencies:
                status_icon = "🔴" if e['status'] == 'Pending' else "🟢"
                print(f"  {status_icon} ID:{e['id']} | {e['room_name']} | {e['status']} | {e['created_at']}")
        else:
            print("  No emergencies found")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("QUICKAID_USERS DATABASE (Regular Users)")
    print("=" * 60)
    
    try:
        conn = get_user_db_connection()
        cur = conn.cursor(dictionary=True)
        
        print("\n👤 Registered Users:")
        cur.execute("SELECT id, username, email, role, created_at FROM users ORDER BY id")
        users = cur.fetchall()
        if users:
            for u in users:
                print(f"  👤 ID:{u['id']} | {u['username']} | {u['email']} | {u['role']} | {u['created_at']}")
        else:
            print("  No registered users found")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    show_databases()
