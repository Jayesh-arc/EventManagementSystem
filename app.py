from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = "123@Jayesh"

# ---------------------------------------
# MySQL Connection (Aiven)
# Replace these values with your Aiven credentials
# ---------------------------------------
db = mysql.connector.connect(
    host=os.getenv("DB_HOST", "your-aiven-hostname"),      # e.g. mysql-xxx.aivencloud.com
    user=os.getenv("DB_USER", "your-aiven-username"),
    password=os.getenv("DB_PASSWORD", "your-aiven-password"),
    database=os.getenv("DB_NAME", "your-database-name"),
    port=int(os.getenv("DB_PORT", 12345))  # your Aiven port (usually 10000+)
)

cursor = db.cursor(dictionary=True)

# ---------------------------------------
# Routes
# ---------------------------------------

@app.route("/")
def home():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    role = request.form["role"].lower()
    if role == "admin":
        return redirect(url_for("admin"))
    elif role == "user":
        return redirect(url_for("user"))
    else:
        flash("Invalid role! Choose 'Admin' or 'User'.")
        return redirect(url_for("home"))

# ---------- ADMIN DASHBOARD ----------
@app.route("/admin")
def admin():
    cursor.execute("SELECT * FROM events ORDER BY id DESC")
    events = cursor.fetchall()
    return render_template("admin.html", events=events)

@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"]
    date = request.form["date"]
    description = request.form["description"]

    cursor.execute("INSERT INTO events (name, date, description) VALUES (%s, %s, %s)", (name, date, description))
    db.commit()
    flash("Event added successfully!")
    return redirect(url_for("admin"))

@app.route("/edit/<int:id>", methods=["POST"])
def edit(id):
    name = request.form["name"]
    date = request.form["date"]
    description = request.form["description"]

    cursor.execute("UPDATE events SET name=%s, date=%s, description=%s WHERE id=%s", (name, date, description, id))
    db.commit()
    flash("Event updated successfully!")
    return redirect(url_for("admin"))

@app.route("/delete/<int:id>")
def delete(id):
    cursor.execute("DELETE FROM events WHERE id=%s", (id,))
    db.commit()
    flash("Event deleted successfully!")
    return redirect(url_for("admin"))

# ---------- USER DASHBOARD ----------
@app.route("/user")
def user():
    cursor.execute("SELECT * FROM events ORDER BY id DESC")
    events = cursor.fetchall()
    return render_template("user.html", events=events)

# ---------------------------------------
# Run app
# ---------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)