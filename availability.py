from datetime import date, time
from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

availability_bp = Blueprint("availability", __name__)

# ROUTES TO BUILD (sitters only):
#   /add_availability     Create + Read: show the form and sitter windows, update data when sitter confirms
#   /edit_window          Update: change Start_Time and/or End_Time,
#   /delete_window        Delete: delete a window
#   /incoming_requests    Read: requests sent to this sitter, with the customer's name, address, and pets
#   /respond_request      Update: set Status to 'Accepted' or 'Declined'
#remember to validate things like end time needs to be after start time and the date cant be in the past
#Date and Start_Time are the primary key
#you should use add_availability.html, incoming_requests.html, edit_window.html (someone needs to make that last one)

@availability_bp.route("/add_availability", methods=["GET", "POST"])
def add_availability():
    if session.get("account_type") != "Sitter":
        return redirect("/login")

    sitter_id = session.get("account_id")

    if request.method == "POST":
        try:
            avail_date = date.fromisoformat(
                request.form.get("Date", "")
            )
            start_time = time.fromisoformat(
                request.form.get("Start_Time", "")
            )
            end_time = time.fromisoformat(
                request.form.get("End_Time", "")
            )
        except (ValueError, TypeError):
            flash("Please enter a valid date and time.")
            return redirect("/add_availability")

        if avail_date < date.today():
            flash("The availability date cannot be in the past.")
            return redirect("/add_availability")

        if end_time <= start_time:
            flash("The end time must be after the start time.")
            return redirect("/add_availability")

        conn = get_db()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT Sitter_ID
                    FROM Availability_Window
                    WHERE Sitter_ID = %s
                      AND Date = %s
                      AND Start_Time = %s
                """, (sitter_id, avail_date, start_time))

                if cur.fetchone():
                    flash("You already have an availability window with that start time.")
                    return redirect("/add_availability")

                cur.execute("""
                    INSERT INTO Availability_Window
                        (Sitter_ID, Date, Start_Time, End_Time)
                    VALUES (%s, %s, %s, %s)
                """, (sitter_id, avail_date, start_time, end_time))

        finally:
            conn.close()

        flash("Availability window added successfully!")
        return redirect("/add_availability")

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT Date, Start_Time, End_Time
                FROM Availability_Window
                WHERE Sitter_ID = %s
                ORDER BY Date, Start_Time
            """, (sitter_id,))

            windows = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "add_availability.html",
        windows=windows
    )
