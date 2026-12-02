from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import check_password_hash
from db import get_db
from pets import pets_bp
from sitters import sitters_bp
from bookings import bookings_bp
from availability import availability_bp

app = Flask(__name__)
app.secret_key = "petmatch-dev-key"
app.register_blueprint(pets_bp)
app.register_blueprint(sitters_bp)
app.register_blueprint(bookings_bp)
app.register_blueprint(availability_bp)

@app.route("/test")
def test():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT Account_ID, Username, Account_Type FROM Account")
        rows = cur.fetchall()
    conn.close()
    return "<br>".join(f"{r['Account_ID']} {r['Username']} {r['Account_Type']}" for r in rows)

@app.route("/")
@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login_submit():
    username = request.form["Username"]
    password = request.form["Password"]
    account_type = request.form["Account_Type"]

    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(
            "SELECT Account_ID, Password_Hash, Account_Type FROM Account WHERE Username = %s",
            (username,),
        )
        account = cur.fetchone()
    conn.close()

    if account is None or not check_password_hash(account["Password_Hash"], password):
        flash("Wrong username or password.")
        return redirect("/login")

    if account["Account_Type"] != account_type:
        flash("This account is a " + account["Account_Type"] + " account. Use the other login section.")
        return redirect("/login")

    session["account_id"] = account["Account_ID"]
    session["account_type"] = account["Account_Type"]

    if account_type == "Customer":
        return redirect("/customer_home")
    return redirect("/sitter_home")

@app.route("/customer_home")
def customer_home():
    if session.get("account_type") != "Customer":
        return redirect("/login")
    return render_template("customer_home.html")


@app.route("/sitter_home")
def sitter_home():
    if session.get("account_type") != "Sitter":
        return redirect("/login")
    return render_template("sitter_home.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect("/login")
