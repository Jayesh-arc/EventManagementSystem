from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

# MySQL connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="python",  # 🔹 Change this
    database="event_management"
)
cursor = conn.cursor(dictionary=True)

@app.route('/')
def index():
    cursor.execute("SELECT * FROM events ORDER BY event_date ASC")
    events = cursor.fetchall()
    return render_template('index.html', events=events)

@app.route('/add', methods=['POST'])
def add_event():
    name = request.form['name']
    location = request.form['location']
    capacity = request.form['capacity']
    date = request.form['date']
    description = request.form['description']

    cursor.execute("""
        INSERT INTO events (event_name, location, capacity, event_date, description)
        VALUES (%s, %s, %s, %s, %s)
    """, (name, location, capacity, date, description))
    conn.commit()
    return redirect('/')

@app.route('/edit/<int:event_id>')
def edit_event(event_id):
    cursor.execute("SELECT * FROM events WHERE event_id = %s", (event_id,))
    event = cursor.fetchone()
    return render_template('edit.html', event=event)

@app.route('/update/<int:event_id>', methods=['POST'])
def update_event(event_id):
    name = request.form['name']
    location = request.form['location']
    capacity = request.form['capacity']
    date = request.form['date']
    description = request.form['description']

    cursor.execute("""
        UPDATE events SET event_name=%s, location=%s, capacity=%s, event_date=%s, description=%s
        WHERE event_id=%s
    """, (name, location, capacity, date, description, event_id))
    conn.commit()
    return redirect('/')

@app.route('/delete/<int:event_id>')
def delete_event(event_id):
    cursor.execute("DELETE FROM events WHERE event_id = %s", (event_id,))
    conn.commit()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
