from flask import Flask, render_template, request, redirect, session
import sqlite3

from ml.model import recommend_scholarships

app = Flask(__name__)
app.secret_key = "secretkey123"


# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect("/login")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database/database.db")
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users(name,email,password) VALUES (?,?,?)",
            (name, email, password)
        )

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database/database.db")
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = user[1]
            session["user_id"] = user[0]
            return redirect("/dashboard")

        return "Invalid Credentials"

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    return render_template("dashboard.html", user=session["user"])


# ---------------- RECOMMEND ----------------
@app.route("/recommend", methods=["POST"])
def recommend():

    if "user" not in session:
        return redirect("/login")

    cgpa = float(request.form["cgpa"])
    income = float(request.form["income"])
    user_id = session["user_id"]

    conn = sqlite3.connect("database/database.db")
    cur = conn.cursor()

    # remove old profile
    cur.execute("DELETE FROM profiles WHERE user_id=?", (user_id,))

    # insert new profile
    cur.execute("""
        INSERT INTO profiles(user_id,cgpa,income)
        VALUES (?,?,?)
    """, (user_id, cgpa, income))

    conn.commit()
    conn.close()

    results = recommend_scholarships(cgpa, income)

    return render_template("recommendations.html", scholarships=results)


# ---------------- APPLY ----------------
@app.route("/apply", methods=["POST"])
def apply():

    if "user" not in session:
        return redirect("/login")

    scholarship = request.form["scholarship"]
    amount = request.form["amount"]
    user_id = session["user_id"]

    conn = sqlite3.connect("database/database.db")
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO applications(user_id, scholarship_name, amount)
        VALUES (?,?,?)
    """, (user_id, scholarship, amount))

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ---------------- ANALYTICS ----------------
@app.route("/analytics")
def analytics():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database/database.db")
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM users")
    users = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM applications")
    apps = cur.fetchone()[0]

    cur.execute("SELECT AVG(cgpa) FROM profiles")
    avg_cgpa = cur.fetchone()[0] or 0

    cur.execute("SELECT AVG(income) FROM profiles")
    avg_income = cur.fetchone()[0] or 0

    cur.execute("""
        SELECT scholarship_name
        FROM applications
        GROUP BY scholarship_name
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """)

    top = cur.fetchone()
    top_scholarship = top[0] if top else "None"

    conn.close()

    return render_template(
        "analytics.html",
        users=users,
        applications=apps,
        avg_cgpa=round(avg_cgpa, 2),
        avg_income=round(avg_income, 2),
        top_scholarship=top_scholarship
    )


# ---------------- PROFILE ----------------
@app.route("/profile")
def profile():

    if "user" not in session:
        return redirect("/login")

    user_id = session["user_id"]

    conn = sqlite3.connect("database/database.db")
    cur = conn.cursor()

    cur.execute("SELECT cgpa, income FROM profiles WHERE user_id=?", (user_id,))
    profile_data = cur.fetchone()

    cur.execute("""
        SELECT scholarship_name, amount
        FROM applications
        WHERE user_id=?
    """, (user_id,))

    applications = cur.fetchall()

    conn.close()

    return render_template(
        "profile.html",
        user=session["user"],
        profile=profile_data,
        applications=applications
    )


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)