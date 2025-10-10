from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "default_secret_key")
bcrypt = Bcrypt(app)

# Database connection using environment variables
db = mysql.connector.connect(
    host=os.environ.get("MYSQL_HOST"),
    user=os.environ.get("MYSQL_USER"),
    password=os.environ.get("MYSQL_PASSWORD"),
    database=os.environ.get("MYSQL_DB")
)

# Temporary route to create tables
@app.route('/initdb')
def init_db():
    try:
        cursor = db.cursor()
        # Events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INT AUTO_INCREMENT PRIMARY KEY,
                event_name VARCHAR(255) NOT NULL,
                location VARCHAR(255) NOT NULL,
                capacity INT NOT NULL,
                event_date DATE NOT NULL
            );
        """)
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                role ENUM('user','admin') DEFAULT 'user'
            );
        """)
        db.commit()
        return "✅ Tables created successfully!"
    except Exception as e:
        return f"❌ Error: {e}"

# Home page
@app.route('/')
def index():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM events ORDER BY event_date")
    events = cursor.fetchall()
    return render_template('index.html', events=events)

# Register
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')
        role = request.form.get('role', 'user')  # Only admin can set role manually in DB
        try:
            cursor = db.cursor()
            cursor.execute("INSERT INTO users (username,password,role) VALUES (%s,%s,%s)", (username,password,role))
            db.commit()
            flash("✅ Registration successful. You can now log in.", "success")
            return redirect(url_for('login'))
        except mysql.connector.Error as e:
            flash(f"❌ Error: {e}", "danger")
            return redirect(url_for('register'))
    return render_template('register.html')

# Login
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()
        if user and bcrypt.check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash("✅ Logged in successfully!", "success")
            return redirect(url_for('index'))
        else:
            flash("❌ Invalid credentials", "danger")
            return redirect(url_for('login'))
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash("✅ Logged out successfully!", "success")
    return redirect(url_for('index'))

# Add Event
@app.route('/add_event', methods=['GET','POST'])
def add_event():
    if 'role' not in session:
        flash("❌ Login required", "danger")
        return redirect(url_for('login'))
    if request.method == 'POST':
        name = request.form['event_name']
        location = request.form['location']
        capacity = request.form['capacity']
        date = request.form['event_date']
        cursor = db.cursor()
        cursor.execute("INSERT INTO events (event_name,location,capacity,event_date) VALUES (%s,%s,%s,%s)",
                       (name, location, capacity, date))
        db.commit()
        flash("✅ Event added successfully!", "success")
        return redirect(url_for('index'))
    return render_template('add_event.html')

# Edit Event (Admin only)
@app.route('/edit_event/<int:event_id>', methods=['GET','POST'])
def edit_event(event_id):
    if 'role' not in session or session['role'] != 'admin':
        flash("❌ Admin access required", "danger")
        return redirect(url_for('index'))
    cursor = db.cursor(dictionary=True)
    if request.method == 'POST':
        name = request.form['event_name']
        location = request.form['location']
        capacity = request.form['capacity']
        date = request.form['event_date']
        cursor.execute("UPDATE events SET event_name=%s, location=%s, capacity=%s, event_date=%s WHERE id=%s",
                       (name, location, capacity, date, event_id))
        db.commit()
        flash("✅ Event updated successfully!", "success")
        return redirect(url_for('index'))
    cursor.execute("SELECT * FROM events WHERE id=%s", (event_id,))
    event = cursor.fetchone()
    return render_template('edit_event.html', event=event)

# Delete Event (Admin only)
@app.route('/delete_event/<int:event_id>')
def delete_event(event_id):
    if 'role' not in session or session['role'] != 'admin':
        flash("❌ Admin access required", "danger")
        return redirect(url_for('index'))
    cursor = db.cursor()
    cursor.execute("DELETE FROM events WHERE id=%s", (event_id,))
    db.commit()
    flash("✅ Event deleted successfully!", "success")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)