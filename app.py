import mysql.connector
import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.secret_key = "jayesh_secret_key"
bcrypt = Bcrypt(app)

# --- MySQL Connection ---
db = mysql.connector.connect(
    host=os.environ.get("MYSQL_HOST"),           # Aiven host
    user=os.environ.get("MYSQL_USER"),           # Aiven user
    password=os.environ.get("MYSQL_PASSWORD"),   # Aiven password
    database=os.environ.get("MYSQL_DB"),         # Aiven database
    port=int(os.environ.get("MYSQL_PORT", 27754)),
    ssl_disabled=False,
    ssl_ca=os.path.join(os.getcwd(), "ca.pem")  # Make sure ca.pem is uploaded
)

# --- Helper Functions ---
def get_cursor():
    return db.cursor(dictionary=True)

# --- Home Page ---
@app.route('/')
def index():
    return redirect(url_for('login'))

# --- Register ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']  # 'user' or 'admin'
        
        # Only allow admin if already set by existing admin
        if role == 'admin':
            cursor = get_cursor()
            cursor.execute("SELECT * FROM users WHERE role='admin'")
            if cursor.fetchone():
                flash("Admin already exists. Only users can register.")
                return redirect(url_for('register'))

        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        cursor = get_cursor()
        cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                       (username, hashed_pw, role))
        db.commit()
        flash("Registration successful. Please login.")
        return redirect(url_for('login'))
    return render_template("register.html")

# --- Login ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cursor = get_cursor()
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()
        if user and bcrypt.check_password_hash(user['password'], password):
            session['user'] = user['username']
            session['role'] = user['role']
            flash("Login successful!")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials")
    return render_template("login.html")

# --- Dashboard ---
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    cursor = get_cursor()
    cursor.execute("SELECT * FROM events")
    events = cursor.fetchall()
    return render_template("dashboard.html", events=events, role=session['role'])

# --- Add Event ---
@app.route('/add_event', methods=['GET', 'POST'])
def add_event():
    if 'user' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        name = request.form['name']
        date = request.form['date']
        location = request.form['location']
        capacity = request.form['capacity']
        cursor = get_cursor()
        cursor.execute(
            "INSERT INTO events (name, date, location, capacity) VALUES (%s, %s, %s, %s)",
            (name, date, location, capacity)
        )
        db.commit()
        flash("Event added successfully!")
        return redirect(url_for('dashboard'))
    return render_template("add_event.html")

# --- Edit Event ---
@app.route('/edit_event/<int:event_id>', methods=['GET', 'POST'])
def edit_event(event_id):
    if 'user' not in session:
        return redirect(url_for('login'))
    cursor = get_cursor()
    if request.method == 'POST':
        name = request.form['name']
        date = request.form['date']
        location = request.form['location']
        capacity = request.form['capacity']
        cursor.execute(
            "UPDATE events SET name=%s, date=%s, location=%s, capacity=%s WHERE id=%s",
            (name, date, location, capacity, event_id)
        )
        db.commit()
        flash("Event updated!")
        return redirect(url_for('dashboard'))
    cursor.execute("SELECT * FROM events WHERE id=%s", (event_id,))
    event = cursor.fetchone()
    return render_template("edit_event.html", event=event)

# --- Delete Event (Admin Only) ---
@app.route('/delete_event/<int:event_id>')
def delete_event(event_id):
    if 'user' not in session or session['role'] != 'admin':
        flash("Only admin can delete events")
        return redirect(url_for('dashboard'))
    cursor = get_cursor()
    cursor.execute("DELETE FROM events WHERE id=%s", (event_id,))
    db.commit()
    flash("Event deleted!")
    return redirect(url_for('dashboard'))

# --- Logout ---
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully")
    return redirect(url_for('login'))

# --- Run Flask ---
if __name__ == "__main__":
    app.run(debug=True)