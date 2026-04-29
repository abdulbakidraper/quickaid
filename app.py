from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
import datetime
import time
import atexit
import threading
from db_connect import get_db_connection, get_user_db_connection

# Arduino integration
from arduino_manager import start_arduino_listener, trigger_arduino_buzzer, connect_to_arduino, cleanup_arduino_connection, disable_arduino_alarm, enable_arduino_alarm
import atexit
import time

app = Flask(__name__)
app.secret_key = "quickaid_secret_key"

# Thread-safe global variable for Arduino popup data
arduino_popup_data = None
arduino_popup_lock = threading.Lock()

# Global variable for alarm status notifications (for user notifications)
alarm_notification_data = {
    'alarm_enabled': True,
    'last_changed': None,
    'notification_shown_to_users': True  # True means no new notification pending
}
alarm_notification_lock = threading.Lock()

# Global variable for emergency cancellation notifications
# Structure: {user_id: {'emergency_id': id, 'room_name': name, 'type': type, 'reason': reason, 'cancelled_at': datetime, 'shown': False}}
cancellation_notifications = {}
cancellation_notification_lock = threading.Lock()

# Arduino button press handler
def handle_arduino_button(room):
    """Handle emergency button press from Arduino"""
    print(f"[ARDUINO] Emergency triggered from {room}")
    
    # Check if alarm system is enabled
    from arduino_manager import is_alarm_enabled_backend
    alarm_state = is_alarm_enabled_backend()
    print(f"[ARDUINO DEBUG] Current alarm state: {alarm_state}")
    
    if not alarm_state:
        print(f"[ARDUINO] Alarm system is DISABLED - ignoring button press from {room}")
        return  # Don't trigger emergency or buzzer when alarm is disabled
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Initialize room variables
        room_id = None
        room_name = room  # Default to the button name
        
        # First, try to find room by arduino_button mapping (ROOM1, ROOM2, ROOM3)
        try:
            cur.execute("SELECT id, room_name FROM rooms WHERE arduino_button = %s", (room,))
            room_result = cur.fetchone()
            if room_result:
                room_id = room_result[0]
                room_name = room_result[1]
                print(f"[ARDUINO] Found room by button mapping: {room} -> {room_name} (ID: {room_id})")
        except Exception as e:
            # arduino_button column might not exist
            print(f"[ARDUINO] Button mapping check skipped: {e}")
        
        # If not found by button mapping, try room_name
        if not room_id:
            cur.execute("SELECT id, room_name FROM rooms WHERE room_name = %s OR room_name LIKE %s", (room, f"%{room}%"))
            room_result = cur.fetchone()

            if room_result:
                room_id = room_result[0]
                room_name = room_result[1]
            else:
                # Create room if it doesn't exist
                cur.execute("INSERT INTO rooms (room_name, status) VALUES (%s, 'active')", (room,))
                room_id = cur.lastrowid
                room_name = room
                print(f"[ARDUINO] Created new room: {room} (ID: {room_id})")

        # Check if room has any users assigned before triggering emergency
        try:
            cur.execute("SELECT COUNT(*) FROM users WHERE room_id=%s", (room_id,))
            user_count = cur.fetchone()[0]
            if user_count == 0:
                conn.close()
                print(f"[ARDUINO] Skipping emergency for {room_name} - no users assigned to this room")
                return  # Don't trigger emergency or buzzer
        except Exception as check_error:
            # If room_id column doesn't exist in users table, skip the check
            if "room_id" in str(check_error).lower() or "unknown column" in str(check_error).lower():
                print(f"[ARDUINO] Skipping user check - room_id column not found in users table")
            else:
                raise check_error

        # Get the user assigned to this room and their selected/default emergency type
        room_user = 'Arduino System'
        emergency_type = 'General Emergency'
        try:
            cur.execute("SELECT username, selected_emergency_type, default_emergency_type FROM users WHERE room_id=%s LIMIT 1", (room_id,))
            user_result = cur.fetchone()
            if user_result:
                room_user = user_result[0]
                # Use selected_emergency_type if available, otherwise fall back to default_emergency_type
                if user_result[1]:  # selected_emergency_type
                    emergency_type = user_result[1]
                    print(f"[ARDUINO] Found user for room: {room_user}, selected emergency type: {emergency_type}")
                else:
                    emergency_type = user_result[2] if user_result[2] else 'General Emergency'
                    print(f"[ARDUINO] Found user for room: {room_user}, default emergency type: {emergency_type}")
        except Exception as user_error:
            print(f"[ARDUINO] Could not retrieve user: {user_error}")

        # Insert emergency for the room with exact timestamp, assigned user, and their emergency type
        cur.execute(
            "INSERT INTO emergencies (room_id, room_name, type, user, status, created_at, popup_time) VALUES (%s, %s, %s, %s, 'active', NOW(), NOW())",
            (room_id, room_name, emergency_type, room_user)
        )
        emergency_id = cur.lastrowid
        conn.commit()
        conn.close()
        print(f"[ARDUINO] Emergency recorded for {room_name} (ID: {emergency_id})")
        
        # Trigger popup for Arduino button press
        print(f"[ARDUINO] Triggering popup for {room_name} button press")

        # Store emergency data in thread-safe global variable for popup
        with arduino_popup_lock:
            global arduino_popup_data
            arduino_popup_data = {
                'id': emergency_id,
                'room_name': room_name,
                'type': emergency_type,
                'user': room_user,
                'created_at': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            print(f"[ARDUINO POPUP DATA] Stored: {arduino_popup_data}")

        # Trigger buzzer confirmation ONLY if alarm is still enabled
        if is_alarm_enabled_backend():
            trigger_arduino_buzzer(room_name)
        else:
            print(f"[ARDUINO] Alarm disabled - skipping buzzer trigger for {room_name}")
    except Exception as e:
        print(f"[ARDUINO ERROR] Failed to record emergency: {e}")

def should_buzz_for_emergency(room):
    """Determine if buzzer should sound for this room"""
    return True  # Always buzz for hardware emergencies

# Initialize Arduino system with better error handling
def initialize_arduino_system():
    """Initialize Arduino system with proper error handling"""
    try:
        print("[SYSTEM] Initializing Arduino system...")
        
        # First try to connect immediately
        from arduino_manager import connect_to_arduino
        print("[SYSTEM] Attempting immediate Arduino connection...")
        ser = connect_to_arduino()
        if ser:
            print("[SYSTEM] Arduino connected successfully at startup")
        else:
            print("[SYSTEM] Arduino not connected yet - will retry in listener thread")
        
        # Start the listener thread (will use existing connection or create new one)
        start_arduino_listener(handle_arduino_button, should_buzz_for_emergency)
        print("[SYSTEM] Arduino system integrated - waiting for button presses")
        
        # Register cleanup function
        atexit.register(cleanup_arduino_connection)
        print("[SYSTEM] Arduino cleanup registered")
        
    except Exception as e:
        print(f"[SYSTEM ERROR] Could not initialize Arduino system: {e}")
        print("[SYSTEM] Application will continue without Arduino functionality")

# Initialize Arduino system when app starts
initialize_arduino_system()


# ================= LOGIN =================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            return jsonify({'status': 'error', 'message': 'Missing fields'})

        # First check ADMIN database (quickaid)
        conn = None
        user = None
        try:
            conn = get_db_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM users WHERE username=%s", (username,))
            user = cur.fetchone()
        except Exception:
            if conn:
                conn.close()
            return jsonify({'status': 'error', 'message': 'Server error. Please try again.'}), 500
        finally:
            if conn:
                conn.close()
        # If not found in admin DB, check USER database (quickaid_user)
        if not user:
            try:
                conn = get_user_db_connection()
                cur = conn.cursor(dictionary=True)
                cur.execute("SELECT * FROM users WHERE username=%s", (username,))
                user = cur.fetchone()
            except Exception:
                if conn:
                    conn.close()
                return jsonify({'status': 'error', 'message': 'Server error. Please try again.'}), 500
            finally:
                if conn:
                    conn.close()

        # Check credentials and route accordingly
        if user and user['password'] == password:
            session['user_id'] = user['id']
            session['username'] = user['username']
            # Check if admin
            if user['username'].lower() in ['admin', 'administrator'] or user.get('role') == 'admin':
                return jsonify({'status': 'success', 'redirect': '/admin/dashboard'})
            else:
                return jsonify({'status': 'success', 'redirect': '/teastu/user_dashboard'})
        else:
            return jsonify({'status': 'error', 'message': 'Invalid credentials'})

    return render_template('login.html')


# ================= USER LOGIN (REDIRECT TO MAIN LOGIN) =================
@app.route('/user_login')
def user_login_redirect():
    return redirect('/login')


# ================= REGISTER =================
@app.route('/teastu/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email')
        address = request.form.get('address')
        phone = request.form.get('phone')
        birthdate = request.form.get('birthdate')

        if not all([username, password, email, address, phone, birthdate]):
            return jsonify({'status': 'error', 'message': 'All fields required'})

        # Save to USER database (quickaid_user)
        conn = get_user_db_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                INSERT INTO users (username, password, email, address, phone, birthdate, role)
                VALUES (%s, %s, %s, %s, %s, %s, 'user')
            """, (username, password, email, address, phone, birthdate))

            conn.commit()
            return jsonify({'status': 'success'})

        except Exception:
            return jsonify({'status': 'error', 'message': 'User already exists'})

        finally:
            conn.close()

    return render_template("teastu/register.html")


# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ================= HOME =================
@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect('/login')
    # Check if admin or regular user and redirect accordingly
    username = session.get('username', '').lower()
    if username in ['admin', 'administrator']:
        return redirect('/admin/dashboard')
    else:
        return redirect('/teastu/user_dashboard')


# ================= DASHBOARD (ADMIN ONLY) =================
@app.route('/admin/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    # Only allow admin access
    username = session.get('username', '').lower()
    if username not in ['admin', 'administrator']:
        return redirect('/teastu/user_dashboard')

    return render_template("admin/dashboard.html", username=session.get('username'))


# ================= USER DASHBOARD =================
@app.route('/teastu/user_dashboard')
def user_dashboard():
    if 'user_id' not in session:
        return redirect('/login')

    return render_template("teastu/user_dashboard.html", username=session.get('username'))


# ================= ROOMS =================
@app.route('/admin/rooms')
def rooms():
    if 'user_id' not in session:
        return redirect('/login')
    
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM rooms ORDER BY id DESC")
        rooms = cur.fetchall()
        return render_template("admin/rooms.html", username=session.get('username'), rooms=rooms)
    except Exception as e:
        print(f"[ROOMS ERROR] {e}")
        return render_template("admin/rooms.html", username=session.get('username'), rooms=[], error=str(e))
    finally:
        if conn:
            conn.close()

# ================= GET ROOMS API =================
@app.route('/get_rooms')
def get_rooms():
    """Get all available rooms for dropdown selection"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        cur.execute("SELECT id, room_name FROM rooms WHERE status='active' ORDER BY room_name")
        rooms = cur.fetchall()
        
        conn.close()
        return jsonify({'status': 'success', 'rooms': rooms})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= GET USER ROOM API =================
@app.route('/get_user_room')
def get_user_room():
    """Get current user's assigned room"""
    if 'user_id' not in session:
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Get user's room assignment
        user_id = session['user_id']
        cur.execute("SELECT room_id FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()
        
        if not user or not user['room_id']:
            conn.close()
            return jsonify({'status': 'success', 'room_id': None, 'room_name': None})
        
        # Get room details
        cur.execute("SELECT id, room_name FROM rooms WHERE id = %s", (user['room_id'],))
        room = cur.fetchone()
        
        conn.close()
        return jsonify({
            'status': 'success',
            'room_id': room['id'],
            'room_name': room['room_name']
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= TEASTU ROOMS =================
@app.route('/teastu/rooms')
def teastu_rooms():
    if 'user_id' not in session:
        return redirect('/login')
    # Only allow non-admin access
    username = session.get('username', '').lower()
    if username in ['admin', 'administrator']:
        return redirect('/admin/rooms')

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    try:
        # Get current user's room assignment
        user_id = session['user_id']
        cur.execute("SELECT room_id FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()
        
        if not user or not user['room_id']:
            # User not assigned to any room
            conn.close()
            return render_template("teastu/rooms.html", rooms=[], no_room_assigned=True)
        
        # Get only the user's assigned room
        cur.execute("SELECT * FROM rooms WHERE id = %s", (user['room_id'],))
        rooms = cur.fetchall()
        
        conn.close()
        return render_template("teastu/rooms.html", rooms=rooms)
        
    except Exception as e:
        conn.close()
        print(f"[TEASTU ROOMS ERROR] {e}")
        return render_template("teastu/rooms.html", rooms=[], error=str(e))


# ================= EMERGENCIES PAGE =================
@app.route('/emergencies')
def emergencies_redirect():
    """Redirect to appropriate emergencies page based on user role"""
    if 'user_id' not in session:
        return redirect('/login')
    
    # Check if user is admin
    if session.get('username') == 'admin':
        return redirect('/admin/emergencies')
    else:
        return redirect('/teastu/emergencies')

@app.route('/admin/emergencies')
def emergencies():
    if 'user_id' not in session:
        return redirect('/login')
    return render_template("admin/emergencies.html", username=session.get('username'))

# ================= ADMIN HISTORY =================
@app.route('/admin/history')
def admin_history():
    if 'user_id' not in session:
        return redirect('/login')
    return render_template("admin/history.html", username=session.get('username'))

# ================= ARDUINO POPUP TRIGGER =================
@app.route('/check_arduino_popup')
def check_arduino_popup():
    """Check for pending Arduino popup and return data"""
    print(f"[ARDUINO POPUP] Checking for popup")

    with arduino_popup_lock:
        global arduino_popup_data
        if arduino_popup_data:
            popup_data = arduino_popup_data.copy()
            arduino_popup_data = None  # Clear the popup after serving
            print(f"[ARDUINO POPUP] Found popup data: {popup_data}")
            return jsonify({
                'status': 'popup_available',
                'emergency': popup_data
            })
        else:
            print("[ARDUINO POPUP] No popup data found")
            return jsonify({'status': 'no_popup'})


# ================= TEASTU EMERGENCIES PAGE =================
@app.route('/teastu/emergencies')
def teastu_emergencies():
    if 'user_id' not in session:
        return redirect('/login')
    # Only allow non-admin access
    username = session.get('username', '').lower()
    if username in ['admin', 'administrator']:
        return redirect('/admin/emergencies')
    return render_template("teastu/emergencies.html", username=session.get('username'))


# ================= ROOM DETAILS =================
@app.route('/admin/room/<int:room_id>')
def room_details(room_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT * FROM rooms WHERE id=%s", (room_id,))
    room = cur.fetchone()

    if not room:
        conn.close()
        return redirect('/admin/rooms')

    cur.execute("""
        SELECT * FROM emergencies
        WHERE room_id=%s
        ORDER BY created_at DESC
        LIMIT 10
    """, (room_id,))

    emergencies = cur.fetchall()
    conn.close()

    return render_template("admin/room_details.html",
                           room=room,
                           emergencies=emergencies)


# ================= ADD ROOM =================
@app.route('/add_room', methods=['POST'])
def add_room():
    if 'user_id' not in session:
        return redirect('/login')

    room_name = request.form.get('room_name')
    status = request.form.get('status')
    arduino_button = request.form.get('arduino_button', '')
    
    if not room_name:
        return jsonify({'status': 'error', 'message': 'Room name is required'}), 400

    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Check if room name already exists
        cur.execute("SELECT id FROM rooms WHERE room_name=%s", (room_name,))
        if cur.fetchone():
            conn.close()
            return jsonify({'status': 'error', 'message': 'Room name already exists'}), 400
        
        # Check if arduino button is already assigned to another room
        if arduino_button:
            cur.execute("SELECT id FROM rooms WHERE arduino_button=%s", (arduino_button,))
            existing_room = cur.fetchone()
            if existing_room:
                conn.close()
                return jsonify({'status': 'error', 'message': f'{arduino_button} is already assigned to another room'}), 400
        
        # Try to insert with arduino_button column
        try:
            cur.execute(
                "INSERT INTO rooms (room_name, status, arduino_button) VALUES (%s, %s, %s)",
                (room_name, status, arduino_button if arduino_button else None)
            )
        except Exception as column_error:
            # If arduino_button column doesn't exist, insert without it
            if "arduino_button" in str(column_error).lower() or "unknown column" in str(column_error).lower():
                cur.execute(
                    "INSERT INTO rooms (room_name, status) VALUES (%s, %s)",
                    (room_name, status)
                )
                print(f"[ADD ROOM] Arduino button mapping skipped - arduino_button column not found")
            else:
                raise column_error
        
        conn.commit()
        return redirect('/admin/rooms')
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"[ADD ROOM ERROR] {e}")
        return jsonify({'status': 'error', 'message': f'Failed to add room: {str(e)}'}), 500
    finally:
        if conn:
            conn.close()


# ================= DELETE ROOM =================
@app.route('/delete_room/<int:id>')
def delete_room(id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Check if room has associated emergencies first
        cur.execute("SELECT COUNT(*) FROM emergencies WHERE room_id=%s", (id,))
        emergency_count = cur.fetchone()[0]
        
        if emergency_count > 0:
            # Update emergencies to remove room reference instead of deleting
            cur.execute("UPDATE emergencies SET room_id=NULL WHERE room_id=%s", (id,))
        
        # Now delete the room
        cur.execute("DELETE FROM rooms WHERE id=%s", (id,))
        conn.commit()
        
        return redirect('/admin/rooms')
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"[DELETE ROOM ERROR] {e}")
        return jsonify({'status': 'error', 'message': f'Failed to delete room: {str(e)}'}), 500
    finally:
        if conn:
            conn.close()


# ================= SEND EMERGENCY (AJAX) =================
@app.route('/send_emergency_api/<int:room_id>', methods=['POST'])
def send_emergency_api(room_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    # Check if alarm system is enabled
    from arduino_manager import is_alarm_enabled_backend
    if not is_alarm_enabled_backend():
        print(f"[EMERGENCY] Alarm system is disabled - user {session.get('username')} cannot trigger emergency")
        return jsonify({
            'status': 'error',
            'message': 'Alarm system is currently disabled by admin. Emergency cannot be triggered.'
        }), 403

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # Get emergency type from request
        data = request.get_json() if request.is_json else {}
        emergency_type = data.get('emergency_type', 'General Emergency')

        # Get room name for the emergency record
        cur.execute("SELECT room_name FROM rooms WHERE id=%s", (room_id,))
        room = cur.fetchone()
        room_name = room[0] if room else 'Unknown Room'

        # Check if room has any users assigned
        try:
            cur.execute("SELECT COUNT(*) FROM users WHERE room_id=%s", (room_id,))
            user_count = cur.fetchone()[0]
            if user_count == 0:
                conn.close()
                return jsonify({
                    'status': 'error',
                    'message': f'Cannot trigger emergency for {room_name}. No users are assigned to this room.'
                }), 400
        except Exception as check_error:
            # If room_id column doesn't exist in users table, skip the check
            if "room_id" in str(check_error).lower() or "unknown column" in str(check_error).lower():
                print(f"[EMERGENCY] Skipping user check - room_id column not found in users table")
            else:
                raise check_error

        # Insert emergency with type and user
        cur.execute(
            "INSERT INTO emergencies (room_id, room_name, type, user, status, created_at) VALUES (%s, %s, %s, %s, 'Pending', NOW())",
            (room_id, room_name, emergency_type, session.get('username', 'Unknown'))
        )
        conn.commit()

        conn.close()
        return jsonify({
            'status': 'success',
            'message': f'{emergency_type} triggered for {room_name}',
            'room_id': room_id,
            'emergency_type': emergency_type,
            'id': cur.lastrowid,
            'room_name': room_name,
            'user': session.get('username', 'Unknown')
        })
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= SAVE SELECTED EMERGENCY TYPE =================
@app.route('/save_selected_emergency_type', methods=['POST'])
def save_selected_emergency_type():
    """Save user's selected emergency type for Arduino button integration"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        data = request.get_json() if request.is_json else {}
        emergency_type = data.get('emergency_type', '')

        if not emergency_type:
            conn.close()
            return jsonify({'status': 'error', 'message': 'Emergency type is required'}), 400

        # Update the user's selected emergency type
        cur.execute(
            "UPDATE users SET selected_emergency_type = %s WHERE id = %s",
            (emergency_type, session['user_id'])
        )
        conn.commit()
        conn.close()

        print(f"[SELECTED TYPE] User {session.get('username')} selected emergency type: {emergency_type}")

        return jsonify({
            'status': 'success',
            'message': f'Emergency type "{emergency_type}" selected. Press Arduino button to trigger.',
            'emergency_type': emergency_type
        })
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= API: EMERGENCIES =================
@app.route('/get_emergencies')
def get_emergencies():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("""
        SELECT e.id, r.room_name, e.status, e.type, e.user, e.created_at
        FROM emergencies e
        JOIN rooms r ON r.id = e.room_id
        WHERE e.status='Pending'
        ORDER BY e.id DESC
    """)

    data = cur.fetchall()
    conn.close()

    return jsonify(data)


# ================= API: ALL EMERGENCIES =================
@app.route('/get_all_emergencies')
def get_all_emergencies():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("""
        SELECT e.id, r.room_name, e.status, e.type, e.user, e.created_at, e.cancellation_reason
        FROM emergencies e
        JOIN rooms r ON r.id = e.room_id
        WHERE e.status != 'Resolved'
        ORDER BY e.created_at DESC
    """)

    data = cur.fetchall()
    conn.close()

    return jsonify(data)


# ================= API: RESOLVED EMERGENCIES =================
@app.route('/get_resolved_emergencies')
def get_resolved_emergencies():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("""
        SELECT e.id, r.room_name, e.user, e.status, e.type, e.created_at, e.feedback
        FROM emergencies e
        JOIN rooms r ON r.id = e.room_id
        WHERE e.status = 'Resolved'
        ORDER BY e.created_at DESC
    """)

    data = cur.fetchall()
    conn.close()

    return jsonify(data)


# ================= API: USER-SPECIFIC EMERGENCIES =================
@app.route('/get_user_emergencies')
def get_user_emergencies():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    try:
        # Get current user's room assignment
        user_id = session['user_id']
        cur.execute("SELECT room_id FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()
        
        if not user or not user['room_id']:
            # User not assigned to any room, return empty list
            conn.close()
            return jsonify([])
        
        # Get emergencies only for user's assigned room
        cur.execute("""
            SELECT e.id, r.room_name, e.status, e.type, e.created_at, e.cancellation_reason
            FROM emergencies e
            JOIN rooms r ON r.id = e.room_id
            WHERE e.room_id = %s
            ORDER BY e.created_at DESC
        """, (user['room_id'],))

        data = cur.fetchall()
        conn.close()
        return jsonify(data)
        
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500


# ================= RESOLVE EMERGENCY =================
@app.route('/resolve_emergency/<int:emergency_id>', methods=['POST'])
def resolve_emergency(emergency_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            "UPDATE emergencies SET status='Resolved' WHERE id=%s",
            (emergency_id,)
        )
        conn.commit()
        conn.close()
        return jsonify({'status': 'success', 'message': 'Emergency resolved'})
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= CANCEL EMERGENCY =================
@app.route('/cancel_emergency/<int:emergency_id>', methods=['POST'])
def cancel_emergency(emergency_id):
    """Cancel an emergency with a reason - admin only"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    # Only allow admin access
    username = session.get('username', '').lower()
    if username not in ['admin', 'administrator']:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json() or {}
    cancellation_reason = data.get('cancellation_reason', '').strip()

    if not cancellation_reason:
        return jsonify({'status': 'error', 'message': 'Cancellation reason is required'}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    try:
        # Get emergency details before cancelling (for notification)
        cur.execute(
            "SELECT room_id, room_name, type, user FROM emergencies WHERE id=%s",
            (emergency_id,)
        )
        emergency = cur.fetchone()

        # Update emergency status
        cur.execute(
            "UPDATE emergencies SET status='Cancelled', cancellation_reason=%s WHERE id=%s",
            (cancellation_reason, emergency_id)
        )
        conn.commit()

        # Create cancellation notification for the user who triggered the emergency
        if emergency:
            try:
                # Find the user who triggered this emergency (match by username)
                user_db = get_db_connection()
                user_cur = user_db.cursor(dictionary=True)
                user_cur.execute(
                    "SELECT id, room_id FROM users WHERE username = %s",
                    (emergency['user'],)
                )
                triggering_user = user_cur.fetchone()
                user_db.close()

                if triggering_user:
                    user_id = triggering_user['id']
                    global cancellation_notifications
                    with cancellation_notification_lock:
                        cancellation_notifications[user_id] = {
                            'emergency_id': emergency_id,
                            'room_name': emergency['room_name'],
                            'type': emergency['type'] or 'General Emergency',
                            'reason': cancellation_reason,
                            'cancelled_at': datetime.datetime.now(),
                            'shown': False
                        }
                    print(f"[CANCEL NOTIFY] Notification created for user {user_id} (emergency #{emergency_id})")
            except Exception as notify_error:
                print(f"[CANCEL NOTIFY] Error creating notification: {notify_error}")

        conn.close()
        return jsonify({
            'status': 'success',
            'message': 'Emergency cancelled successfully',
            'cancellation_reason': cancellation_reason
        })
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= DELETE EMERGENCY =================
@app.route('/delete_emergency/<int:emergency_id>', methods=['DELETE'])
def delete_emergency(emergency_id):
    """Delete an emergency record"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("DELETE FROM emergencies WHERE id = %s", (emergency_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Emergency deleted'})
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= BULK DELETE EMERGENCIES =================
@app.route('/bulk_delete_emergencies', methods=['DELETE'])
def bulk_delete_emergencies():
    """Delete multiple emergency records"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        emergency_ids = data.get('emergency_ids', [])
        
        if not emergency_ids:
            return jsonify({'status': 'error', 'message': 'No emergency IDs provided'}), 400
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Create placeholders for the IN clause
        placeholders = ','.join(['%s'] * len(emergency_ids))
        
        cur.execute(f"DELETE FROM emergencies WHERE id IN ({placeholders})", emergency_ids)
        deleted_count = cur.rowcount
        conn.commit()
        conn.close()
        
        return jsonify({
            'status': 'success', 
            'message': f'{deleted_count} emergencies deleted',
            'deleted_count': deleted_count
        })
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= SET EMERGENCY TO PENDING =================
@app.route('/set_pending/<int:emergency_id>', methods=['POST'])
def set_pending(emergency_id):
    """Set emergency status to pending"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("UPDATE emergencies SET status = 'Pending' WHERE id = %s", (emergency_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Emergency set to pending'})
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= CREATE EMERGENCY (MANUAL) =================
@app.route('/create_emergency', methods=['POST'])
def create_emergency():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    # Check if alarm system is enabled
    from arduino_manager import is_alarm_enabled_backend
    if not is_alarm_enabled_backend():
        print(f"[EMERGENCY] Alarm system is disabled - user {session.get('username')} cannot create emergency")
        return jsonify({
            'status': 'error',
            'message': 'Alarm system is currently disabled by admin. Emergency cannot be created.'
        }), 403

    data = request.get_json()
    room_id = data.get('room_id', 1)
    emergency_type = data.get('type', 'General Emergency')
    severity = data.get('severity', 'high')
    message = data.get('message', 'Manual emergency triggered')
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "INSERT INTO emergencies (room_id, type, severity, message, status, created_at) VALUES (%s, %s, %s, %s, 'Pending', NOW())",
            (room_id, emergency_type, severity, message)
        )
        conn.commit()
        emergency_id = cur.lastrowid
        conn.close()
        return jsonify({'status': 'success', 'id': emergency_id, 'message': 'Emergency created'})
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= USER MANAGEMENT =================
@app.route('/admin/user_management')
def user_management():
    if 'user_id' not in session:
        return redirect('/login')
    # Only allow admin access
    username = session.get('username', '').lower()
    if username not in ['admin', 'administrator']:
        return redirect('/teastu/user_dashboard')
    
    return render_template("admin/user_management.html", username=session.get('username'))


# ================= CREATE USER =================
@app.route('/create_user', methods=['POST'])
def create_user():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    # Only allow admin access
    username = session.get('username', '').lower()
    if username not in ['admin', 'administrator']:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    role = data.get('role', 'student')
    room_id = data.get('room_id', '')  # Room assignment
    emergency_type = data.get('emergency_type', '')  # Default emergency type
    address = data.get('address', '')
    phone = data.get('phone', '')
    birthdate = data.get('birthdate', '')
    
    if not all([username, password, email, role]):
        return jsonify({'status': 'error', 'message': 'Username, password, email, and role are required'})
    
    if role not in ['student', 'teacher', 'admin', 'teastu']:
        return jsonify({'status': 'error', 'message': 'Invalid role'})
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Check if username already exists
        cur.execute("SELECT id FROM users WHERE username=%s", (username,))
        if cur.fetchone():
            conn.close()
            return jsonify({'status': 'error', 'message': 'Username already exists'})
        
        # Check if email already exists
        cur.execute("SELECT id FROM users WHERE email=%s", (email,))
        if cur.fetchone():
            conn.close()
            return jsonify({'status': 'error', 'message': 'Email already exists'})
        
        # Validate room_id if provided
        room_name = None
        if room_id:
            cur.execute("SELECT room_name FROM rooms WHERE id=%s", (room_id,))
            room_result = cur.fetchone()
            if not room_result:
                conn.close()
                return jsonify({'status': 'error', 'message': 'Invalid room selected'})
            room_name = room_result[0]
        
        # Create new user with room assignment and emergency type (handle missing columns)
        try:
            cur.execute("""
                INSERT INTO users (username, password, email, role, room_id, default_emergency_type, address, phone, birthdate, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """, (username, password, email, role, room_id if room_id else None, emergency_type if emergency_type else 'General Emergency', address, phone, birthdate))
        except Exception as column_error:
            # If default_emergency_type column doesn't exist, try without it
            if "default_emergency_type" in str(column_error).lower() or "unknown column" in str(column_error).lower():
                try:
                    cur.execute("""
                        INSERT INTO users (username, password, email, role, room_id, address, phone, birthdate, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                    """, (username, password, email, role, room_id if room_id else None, address, phone, birthdate))
                    print(f"[CREATE USER] Emergency type skipped - default_emergency_type column not found in database")
                except Exception as room_error:
                    # If room_id column also doesn't exist, try without both
                    if "room_id" in str(room_error).lower() or "unknown column" in str(room_error).lower():
                        cur.execute("""
                            INSERT INTO users (username, password, email, role, address, phone, birthdate, created_at)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
                        """, (username, password, email, role, address, phone, birthdate))
                        print(f"[CREATE USER] Room assignment and emergency type skipped - columns not found in database")
                    else:
                        raise room_error
            else:
                raise column_error
        
        conn.commit()
        user_id = cur.lastrowid
        conn.close()
        
        # Prepare success message with room info
        success_message = f'{role.capitalize()} created successfully'
        if room_name:
            success_message += f' and assigned to {room_name}'
        
        return jsonify({'status': 'success', 'user_id': user_id, 'message': success_message})
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= GET USERS =================
@app.route('/get_users')
def get_users():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    # Only allow admin access
    username = session.get('username', '').lower()
    if username not in ['admin', 'administrator']:
        return jsonify({'error': 'Unauthorized'}), 401
    
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    
    try:
        cur.execute("""
            SELECT u.id, u.username, u.email, u.role, u.address, u.phone, u.birthdate, u.created_at,
                   u.room_id, r.room_name
            FROM users u
            LEFT JOIN rooms r ON u.room_id = r.id
            ORDER BY u.created_at DESC
        """)
        users = cur.fetchall()
        conn.close()
        return jsonify({'status': 'success', 'users': users})
    except Exception as e:
        # If room_id column doesn't exist, try without it
        if "room_id" in str(e).lower() or "unknown column" in str(e).lower():
            try:
                cur.execute("""
                    SELECT id, username, email, role, address, phone, birthdate, created_at
                    FROM users
                    ORDER BY created_at DESC
                """)
                users = cur.fetchall()
                conn.close()
                return jsonify({'status': 'success', 'users': users})
            except Exception as e2:
                conn.close()
                return jsonify({'status': 'error', 'message': str(e2)}), 500
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= UPDATE USER =================
@app.route('/update_user', methods=['PUT'])
def update_user():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    # Only allow admin access
    username = session.get('username', '').lower()
    if username not in ['admin', 'administrator']:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    user_id = data.get('id')
    username_update = data.get('username')
    email = data.get('email')
    role = data.get('role')
    room_id = data.get('room_id', '')
    address = data.get('address', '')
    phone = data.get('phone', '')
    birthdate = data.get('birthdate', '')
    password = data.get('password')  # Optional - only if provided
    
    if not all([user_id, username_update, email, role]):
        return jsonify({'status': 'error', 'message': 'User ID, username, email, and role are required'})
    
    if role not in ['student', 'teacher', 'admin', 'teastu']:
        return jsonify({'status': 'error', 'message': 'Invalid role'})
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Check if username already exists (excluding current user)
        cur.execute("SELECT id FROM users WHERE username=%s AND id!=%s", (username_update, user_id))
        if cur.fetchone():
            conn.close()
            return jsonify({'status': 'error', 'message': 'Username already exists'})
        
        # Check if email already exists (excluding current user)
        cur.execute("SELECT id FROM users WHERE email=%s AND id!=%s", (email, user_id))
        if cur.fetchone():
            conn.close()
            return jsonify({'status': 'error', 'message': 'Email already exists'})
        
        # Validate room_id if provided
        room_name = None
        if room_id:
            cur.execute("SELECT room_name FROM rooms WHERE id=%s", (room_id,))
            room_result = cur.fetchone()
            if not room_result:
                conn.close()
                return jsonify({'status': 'error', 'message': 'Invalid room selected'})
            room_name = room_result[0]
        
        # Build update query dynamically based on provided fields
        update_fields = ['username=%s', 'email=%s', 'role=%s']
        update_values = [username_update, email, role]
        
        if room_id:
            update_fields.append('room_id=%s')
            update_values.append(room_id)
        
        if address:
            update_fields.append('address=%s')
            update_values.append(address)
        
        if phone:
            update_fields.append('phone=%s')
            update_values.append(phone)
        
        if birthdate:
            update_fields.append('birthdate=%s')
            update_values.append(birthdate)
        
        if password:
            update_fields.append('password=%s')
            update_values.append(password)
        
        update_fields.append('updated_at=NOW()')
        update_values.append(user_id)
        
        # Try to update with room_id column
        try:
            update_query = f"UPDATE users SET {', '.join(update_fields)} WHERE id=%s"
            cur.execute(update_query, update_values)
        except Exception as column_error:
            # If room_id column doesn't exist, retry without it
            if "room_id" in str(column_error).lower() or "unknown column" in str(column_error).lower():
                # Remove room_id from update
                update_fields = [f for f in update_fields if not f.startswith('room_id')]
                update_values = [v for i, v in enumerate(update_values) if i != 3]  # Remove room_id value
                update_query = f"UPDATE users SET {', '.join(update_fields)} WHERE id=%s"
                cur.execute(update_query, update_values)
                print(f"[UPDATE USER] Room assignment skipped - room_id column not found in database")
            else:
                raise column_error
        
        conn.commit()
        conn.close()
        
        # Prepare success message
        success_message = f'{role.capitalize()} updated successfully'
        if room_name:
            success_message += f' and assigned to {room_name}'
        
        return jsonify({'status': 'success', 'message': success_message})
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= DELETE USER =================
@app.route('/delete_user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    # Only allow admin access
    username = session.get('username', '').lower()
    if username not in ['admin', 'administrator']:
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Prevent admin from deleting themselves
    if user_id == session.get('user_id'):
        return jsonify({'status': 'error', 'message': 'Cannot delete your own account'})
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Check if user exists
        cur.execute("SELECT username FROM users WHERE id=%s", (user_id,))
        user = cur.fetchone()
        if not user:
            conn.close()
            return jsonify({'status': 'error', 'message': 'User not found'})
        
        # Prevent deletion of main admin accounts
        if user[0].lower() in ['admin', 'administrator']:
            conn.close()
            return jsonify({'status': 'error', 'message': 'Cannot delete admin accounts'})
        
        # Delete user
        cur.execute("DELETE FROM users WHERE id=%s", (user_id,))
        conn.commit()
        conn.close()
        return jsonify({'status': 'success', 'message': 'User deleted successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= PUBLIC EMERGENCY API =================
@app.route('/public_emergencies')
def public_emergencies():
    """Public endpoint for emergency broadcasting (no auth required)"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT e.id, e.room_name, e.type, e.status, e.user, e.created_at, e.message
            FROM emergencies e
            WHERE e.status='active' OR e.status='Pending'
            ORDER BY e.id DESC
            LIMIT 10
        """)
        
        emergencies = cur.fetchall()
        conn.close()
        
        return jsonify({'emergencies': emergencies})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ================= UPDATE EMERGENCY TRIGGER TIME =================
@app.route('/update_emergency_trigger_time', methods=['POST'])
def update_emergency_trigger_time():
    """Update emergency trigger time to match alert box appearance time"""
    try:
        data = request.get_json()
        emergency_id = data.get('emergency_id')
        trigger_time = data.get('trigger_time')
        
        if not emergency_id or not trigger_time:
            return jsonify({'status': 'error', 'message': 'Missing emergency_id or trigger_time'}), 400
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Update the emergency record with alert box appearance time as trigger time
        cur.execute(
            "UPDATE emergencies SET created_at = %s WHERE id = %s",
            (trigger_time, emergency_id)
        )
        
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Trigger time updated to match alert box time'})
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= SUBMIT EMERGENCY FEEDBACK =================
@app.route('/submit_emergency_feedback', methods=['POST'])
def submit_emergency_feedback():
    """Submit feedback for a resolved emergency"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    emergency_id = data.get('emergency_id')
    feedback = data.get('feedback')
    rating = data.get('rating', 5)
    
    if not emergency_id or not feedback:
        return jsonify({'status': 'error', 'message': 'Emergency ID and feedback are required'}), 400
    
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    
    try:
        # Check if emergency exists and is resolved
        cur.execute("SELECT id, status FROM emergencies WHERE id=%s", (emergency_id,))
        emergency = cur.fetchone()
        
        if not emergency:
            conn.close()
            return jsonify({'status': 'error', 'message': 'Emergency not found'}), 404
        
        if emergency['status'] != 'Resolved':
            conn.close()
            return jsonify({'status': 'error', 'message': 'Feedback can only be submitted for resolved emergencies'}), 400
        
        # Check if user already submitted feedback for this emergency
        user_id = session['user_id']
        cur.execute(
            "SELECT id FROM emergency_feedback WHERE emergency_id=%s AND user_id=%s",
            (emergency_id, user_id)
        )
        existing_feedback = cur.fetchone()
        
        if existing_feedback:
            conn.close()
            return jsonify({'status': 'error', 'message': 'You have already submitted feedback for this emergency'}), 400
        
        # Insert feedback
        cur.execute(
            "INSERT INTO emergency_feedback (emergency_id, user_id, feedback, rating, created_at) VALUES (%s, %s, %s, %s, NOW())",
            (emergency_id, user_id, feedback, rating)
        )
        
        conn.commit()
        conn.close()
        return jsonify({'status': 'success', 'message': 'Feedback submitted successfully'})
        
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= GET EMERGENCY FEEDBACK =================
@app.route('/get_emergency_feedback/<int:emergency_id>')
def get_emergency_feedback(emergency_id):
    """Get feedback for a specific emergency (admin only)"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    # Only allow admin access
    username = session.get('username', '').lower()
    if username not in ['admin', 'administrator']:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    try:
        # First check if there's feedback in the emergency_feedback table
        cur.execute("""
            SELECT ef.id, ef.feedback, ef.rating, ef.created_at,
                   u.username, u.email
            FROM emergency_feedback ef
            JOIN users u ON ef.user_id = u.id
            WHERE ef.emergency_id = %s
            ORDER BY ef.created_at DESC
        """, (emergency_id,))

        feedback_list = cur.fetchall()

        # If no feedback in emergency_feedback table, check emergencies table feedback column
        if not feedback_list:
            cur.execute(
                "SELECT feedback FROM emergencies WHERE id = %s",
                (emergency_id,)
            )
            result = cur.fetchone()
            if result and result['feedback']:
                conn.close()
                return jsonify({
                    'status': 'success',
                    'feedback': [{'feedback': result['feedback'], 'username': 'System'}]
                })

        conn.close()
        return jsonify({'status': 'success', 'feedback': feedback_list})

    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ================= ALARM CONTROL API =================
@app.route('/api/alarm/status', methods=['GET'])
def get_alarm_status():
    """Get current alarm status"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    from arduino_manager import is_alarm_enabled_backend
    return jsonify({
        'status': 'success',
        'alarm_enabled': is_alarm_enabled_backend()
    })

@app.route('/api/alarm/toggle', methods=['POST'])
def toggle_alarm():
    """Toggle alarm on/off (admin only)"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    # Only allow admin access
    username = session.get('username', '').lower()
    if username not in ['admin', 'administrator']:
        return jsonify({'error': 'Unauthorized'}), 401

    from arduino_manager import set_alarm_state, is_alarm_enabled_backend, disable_arduino_alarm, enable_arduino_alarm, connect_to_arduino

    # Toggle current state
    current_state = is_alarm_enabled_backend()
    new_state = not current_state
    set_alarm_state(new_state)

    # Update notification data for users
    global alarm_notification_data
    with alarm_notification_lock:
        alarm_notification_data['alarm_enabled'] = new_state
        alarm_notification_data['last_changed'] = datetime.datetime.now()
        # Mark that users need to be notified of the state change (both enable and disable)
        alarm_notification_data['notification_shown_to_users'] = False
        action = "enabled" if new_state else "disabled"
        print(f"[ALARM NOTIFICATION] Alarm {action} by admin at {alarm_notification_data['last_changed']}")

    # If disabling alarm, also disable Arduino alarm system (blocks buttons and buzzer)
    if not new_state:
        try:
            disable_arduino_alarm()
            print("[ALARM] Arduino alarm system DISABLED via serial command")
        except Exception as e:
            print(f"[ALARM] Could not disable Arduino alarm: {e}")
    else:
        # If enabling alarm, send ENABLE to Arduino
        try:
            enable_arduino_alarm()
            print("[ALARM] Arduino alarm system ENABLED via serial command")
        except Exception as e:
            print(f"[ALARM] Could not enable Arduino alarm: {e}")

    return jsonify({
        'status': 'success',
        'alarm_enabled': new_state,
        'message': f'Alarm system {"enabled" if new_state else "disabled"}'
    })


@app.route('/api/alarm/notification', methods=['GET'])
def check_alarm_notification():
    """Check if there's a new alarm status notification for users"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Only for non-admin users (students/teachers)
    username = session.get('username', '').lower()
    if username in ['admin', 'administrator']:
        return jsonify({'error': 'Unauthorized'}), 401
    
    global alarm_notification_data
    with alarm_notification_lock:
        # Check if there's a pending notification that hasn't been shown yet
        if not alarm_notification_data['notification_shown_to_users']:
            
            # Check if the change was recent (within last 60 seconds)
            if alarm_notification_data['last_changed']:
                time_diff = (datetime.datetime.now() - alarm_notification_data['last_changed']).total_seconds()
                if time_diff <= 60:  # Within 60 seconds
                    # Mark as shown so we don't keep showing it
                    alarm_notification_data['notification_shown_to_users'] = True
                    
                    # Different message for enabled vs disabled
                    if alarm_notification_data['alarm_enabled']:
                        return jsonify({
                            'status': 'notification',
                            'alarm_enabled': True,
                            'message': '✅ The admin has enabled the alarm system. Emergency alerts are now active.',
                            'changed_at': alarm_notification_data['last_changed'].isoformat()
                        })
                    else:
                        return jsonify({
                            'status': 'notification',
                            'alarm_enabled': False,
                            'message': '⚠️ The admin has disabled the alarm system. Emergency alerts may be delayed.',
                            'changed_at': alarm_notification_data['last_changed'].isoformat()
                        })
        
        # Return current status (no new notification)
        return jsonify({
            'status': 'no_notification',
            'alarm_enabled': alarm_notification_data['alarm_enabled']
        })


# ================= CANCELLATION NOTIFICATION API =================
@app.route('/api/cancellation/notification', methods=['GET'])
def check_cancellation_notification():
    """Check if there's a new emergency cancellation notification for the current user"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    # Only for non-admin users (students/teachers)
    username = session.get('username', '').lower()
    if username in ['admin', 'administrator']:
        return jsonify({'error': 'Unauthorized'}), 401

    user_id = session['user_id']
    global cancellation_notifications

    with cancellation_notification_lock:
        # Check if there's a pending notification for this user
        if user_id in cancellation_notifications:
            notification = cancellation_notifications[user_id]

            # Check if the cancellation was recent (within last 60 seconds)
            time_diff = (datetime.datetime.now() - notification['cancelled_at']).total_seconds()

            if time_diff <= 60 and not notification['shown']:
                # Mark as shown
                notification['shown'] = True

                return jsonify({
                    'status': 'notification',
                    'emergency_id': notification['emergency_id'],
                    'room_name': notification['room_name'],
                    'type': notification['type'],
                    'reason': notification['reason'],
                    'cancelled_at': notification['cancelled_at'].isoformat()
                })
            elif time_diff > 60:
                # Remove old notification
                del cancellation_notifications[user_id]

        return jsonify({'status': 'no_notification'})


# ================= POPUP TEST ROUTE =================
@app.route('/test_popup')
def test_popup():
    """Test page for emergency popup functionality"""
    return render_template('test_popup_now.html')



# ================= USER PROFILE =================
@app.route('/teastu/profile')
def user_profile():
    if 'user_id' not in session:
        return redirect('/login')

    # Only allow non-admin access
    username = session.get('username', '').lower()
    if username in ['admin', 'administrator']:
        return redirect('/admin/dashboard')

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    try:
        # Get current user info with room name
        user_id = session['user_id']
        cur.execute("""
            SELECT u.id, u.username, u.email, u.role, u.address, u.phone, u.birthdate,
                   u.created_at, r.room_name
            FROM users u
            LEFT JOIN rooms r ON u.room_id = r.id
            WHERE u.id = %s
        """, (user_id,))
        user = cur.fetchone()
        conn.close()

        if not user:
            return redirect('/logout')

        # Format created_at if present
        if user.get('created_at') and hasattr(user['created_at'], 'strftime'):
            user['created_at'] = user['created_at'].strftime('%Y-%m-%d')

        return render_template("teastu/profile.html", user=user)
    except Exception as e:
        conn.close()
        print(f"[PROFILE ERROR] {e}")
        # Fallback: try without room join
        try:
            conn = get_db_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT id, username, email, role, address, phone, birthdate, created_at
                FROM users
                WHERE id = %s
            """, (user_id,))
            user = cur.fetchone()
            conn.close()
            if user:
                user['room_name'] = None
                if user.get('created_at') and hasattr(user['created_at'], 'strftime'):
                    user['created_at'] = user['created_at'].strftime('%Y-%m-%d')
                return render_template("teastu/profile.html", user=user)
        except Exception as e2:
            print(f"[PROFILE FALLBACK ERROR] {e2}")
        return redirect('/teastu/user_dashboard')


# ================= USER CHANGE PASSWORD =================
@app.route('/teastu/change_password', methods=['POST'])
def change_password():
    if 'user_id' not in session:
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401

    data = request.get_json() or {}
    current_password = data.get('current_password', '')
    new_password = data.get('new_password', '')

    if not current_password or not new_password:
        return jsonify({'status': 'error', 'message': 'Current password and new password are required'}), 400

    if len(new_password) < 6:
        return jsonify({'status': 'error', 'message': 'New password must be at least 6 characters long'}), 400

    user_id = session['user_id']
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    try:
        # Verify current password
        cur.execute("SELECT password FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()

        if not user:
            conn.close()
            return jsonify({'status': 'error', 'message': 'User not found'}), 404

        if user['password'] != current_password:
            conn.close()
            return jsonify({'status': 'error', 'message': 'Current password is incorrect'}), 400

        # Update password
        cur.execute("UPDATE users SET password = %s WHERE id = %s", (new_password, user_id))
        conn.commit()
        conn.close()

        return jsonify({'status': 'success', 'message': 'Password changed successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'status': 'error', 'message': f'Failed to change password: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True)
