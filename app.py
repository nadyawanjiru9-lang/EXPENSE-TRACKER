from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql
import pymysql.cursors
from pymysql import Error
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = "change-this-to-something-random-and-secret"  # change in production

# ---------- DATABASE CONFIG ----------
# Edit these to match your MySQL setup
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",          # <-- put your MySQL password here
    "database": "expense_tracker"
}


def get_db():
    return pymysql.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        cursorclass=pymysql.cursors.DictCursor
    )
    return mysql.connector.connect(**DB_CONFIG)


# ---------- AUTH HELPER ----------
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


# ---------- PAGES ----------
@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("register.html", error="Please fill in all fields.")

        hashed = generate_password_hash(password)

        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("SELECT id FROM users WHERE username = %s", (username,))
            if cur.fetchone():
                return render_template("register.html", error="Username already taken.")

            cur.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                (username, hashed)
            )
            conn.commit()
            cur.close()
            conn.close()
            return redirect(url_for("login"))
        except Error as e:
            return render_template("register.html", error=f"Database error: {e}")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cur.fetchone()
            cur.close()
            conn.close()

            if user and check_password_hash(user["password"], password):
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                return redirect(url_for("dashboard"))
            else:
                return render_template("login.html", error="Invalid username or password.")
        except Error as e:
            return render_template("login.html", error=f"Database error: {e}")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=session.get("username"))


# ---------- API: EXPENSES ----------
@app.route("/api/expenses", methods=["GET"])
@login_required
def get_expenses():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, title, category, amount, expense_date FROM expenses "
        "WHERE user_id = %s ORDER BY expense_date DESC, id DESC",
        (session["user_id"],)
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()

    # convert date/decimal objects to plain strings/numbers for JSON
    for r in rows:
        r["amount"] = float(r["amount"])
        r["expense_date"] = str(r["expense_date"])

    return jsonify(rows)


@app.route("/api/expenses", methods=["POST"])
@login_required
def add_expense():
    data = request.get_json()
    title = data.get("title", "").strip()
    category = data.get("category", "").strip()
    amount = data.get("amount")
    expense_date = data.get("expense_date")

    if not title or not amount or not expense_date:
        return jsonify({"error": "Missing fields"}), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO expenses (user_id, title, category, amount, expense_date) "
        "VALUES (%s, %s, %s, %s, %s)",
        (session["user_id"], title, category, amount, expense_date)
    )
    conn.commit()
    new_id = cur.lastrowid
    cur.close()
    conn.close()

    return jsonify({"id": new_id}), 201


@app.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
@login_required
def delete_expense(expense_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM expenses WHERE id = %s AND user_id = %s",
        (expense_id, session["user_id"])
    )
    conn.commit()
    deleted = cur.rowcount
    cur.close()
    conn.close()

    if deleted == 0:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"success": True})


if __name__ == "__main__":
    app.run(debug=True)
