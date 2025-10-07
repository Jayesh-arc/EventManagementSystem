from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "jayesh_secret_key"  # Keep this secret for sessions

# --------- MySQL Configuration ---------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="python",  # Replace with your MySQL password
    database="event_management"
)
cursor = db.cursor(dictionary=True)

# --------- Routes ---------

# Home Page
@app.route('/')
def index():
    return render_template('index.html')

# User/Admin Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        role = request.form['role']  # 'admin' or 'user'

        # Only allow admin registration if no admin exists
        if role == 'admin':
            cursor.execute("SELECT * FROM users WHERE role='admin'")
            if cursor.fetchone():
                flash("Admin already exists!", "danger")
                return redirect(url_for('register'))

        cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                       (username, password, role))
        db.commit()
        flash("Registration successful! Please login.", "success")
        return redirect(url_for('login'))
    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash("Logged in successfully!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials!", "danger")
            return redirect(url_for('login'))

    return render_template('login.html')

# Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))

    # Admin sees all events, users see their events
    if session['role'] == 'admin':
        cursor.execute("SELECT * FROM events")
    else:
        cursor.execute("SELECT * FROM events WHERE user_id=%s", (session['user_id'],))
    events = cursor.fetchall()
    return render_template('dashboard.html', events=events)

# Add Event
@app.route('/add_event', methods=['GET', 'POST'])
def add_event():
    if 'user_id' not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))

    if request.method == 'POST':
        event_name = request.form['event_name']
        location = request.form['location']
        event_date = request.form['event_date']
        capacity = request.form['capacity']

        cursor.execute("INSERT INTO events (event_name, location, event_date, capacity, user_id) "
                       "VALUES (%s, %s, %s, %s, %s)",
                       (event_name, location, event_date, capacity, session['user_id']))
        db.commit()
        flash("Event added successfully!", "success")
        return redirect(url_for('dashboard'))

    return render_template('add_event.html')

# Edit Event
@app.route('/edit_event/<int:event_id>', methods=['GET', 'POST'])
def edit_event(event_id):
    if 'user_id' not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))

    cursor.execute("SELECT * FROM events WHERE id=%s", (event_id,))
    event = cursor.fetchone()

    if not event:
        flash("Event not found!", "danger")
        return redirect(url_for('dashboard'))

    # Only admin or owner can edit
    if session['role'] != 'admin' and event['user_id'] != session['user_id']:
        flash("You do not have permission to edit this event!", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        event_name = request.form['event_name']
        location = request.form['location']
        event_date = request.form['event_date']
        capacity = request.form['capacity']

        cursor.execute("UPDATE events SET event_name=%s, location=%s, event_date=%s, capacity=%s WHERE id=%s",
                       (event_name, location, event_date, capacity, event_id))
        db.commit()
        flash("Event updated successfully!", "success")
        return redirect(url_for('dashboard'))

    return render_template('edit_event.html', event=event)

# Delete Event
@app.route('/delete_event/<int:event_id>')
def delete_event(event_id):
    if 'user_id' not in session:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))

    cursor.execute("SELECT * FROM events WHERE id=%s", (event_id,))
    event = cursor.fetchone()

    if not event:
        flash("Event not found!", "danger")
        return redirect(url_for('dashboard'))

    # Only admin or owner can delete
    if session['role'] != 'admin' and event['user_id'] != session['user_id']:
        flash("You do not have permission to delete this event!", "danger")
        return redirect(url_for('dashboard'))

    cursor.execute("DELETE FROM events WHERE id=%s", (event_id,))
    db.commit()
    flash("Event deleted successfully!", "success")
    return redirect(url_for('dashboard'))

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully!", "success")
    return redirect(url_for('login'))

# --------- Run App ---------
if __name__ == '__main__':
    app.run(debug=True)
