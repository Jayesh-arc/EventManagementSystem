from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

# Load environment variables from .env file (local testing)
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "default_secret_key")

# MySQL connection
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.environ.get("MYSQL_HOST"),
            port=int(os.environ.get("MYSQL_PORT", 3306)),
            user=os.environ.get("MYSQL_USER"),
            password=os.environ.get("MYSQL_PASSWORD"),
            database=os.environ.get("MYSQL_DB")
        )
        return connection
    except Error as err:
        print(f"❌ Error connecting to MySQL: {err}")
        return None

# Home / Dashboard
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM events ORDER BY event_date")
    events = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('dashboard.html', events=events)

# Add Event
@app.route('/add', methods=['GET', 'POST'])
def add_event():
    if request.method == 'POST':
        name = request.form['name']
        location = request.form['location']
        capacity = request.form['capacity']
        date = request.form['date']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO events (event_name, location, capacity, event_date) VALUES (%s, %s, %s, %s)",
            (name, location, capacity, date)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("Event added successfully!", "success")
        return redirect(url_for('index'))
    return render_template('add_event.html')

# Edit Event
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_event(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM events WHERE id=%s", (id,))
    event = cursor.fetchone()

    if request.method == 'POST':
        name = request.form['name']
        location = request.form['location']
        capacity = request.form['capacity']
        date = request.form['date']

        cursor.execute(
            "UPDATE events SET event_name=%s, location=%s, capacity=%s, event_date=%s WHERE id=%s",
            (name, location, capacity, date, id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("Event updated successfully!", "success")
        return redirect(url_for('index'))

    cursor.close()
    conn.close()
    return render_template('edit_event.html', event=event)

# Delete Event
@app.route('/delete/<int:id>', methods=['POST'])
def delete_event(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM events WHERE id=%s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Event deleted successfully!", "success")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)