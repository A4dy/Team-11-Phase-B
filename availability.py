
from datetime import date, time, timedelta
from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

availability_bp = Blueprint("availability", __name__)

def format_time(value):
    if isinstance(value, timedelta):
        total_seconds = int(value.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        value = time(hours, minutes)

    return value.strftime("%I:%M %p").lstrip("0")

# ROUTES TO BUILD (sitters only):
#   /add_availability
#   /edit_window
#   /delete_window
#   /incoming_requests
#   /respond_request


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

            # Automatically remove past availability windows
            cur.execute("""
                DELETE FROM Availability_Window
                WHERE Sitter_ID = %s
                  AND Date < %s
            """, (sitter_id, date.today()))

            # Retrieve remaining availability windows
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


@availability_bp.route("/edit_window", methods=["GET", "POST"])
def edit_window():
    if session.get("account_type") != "Sitter":
        return redirect("/login")

    sitter_id = session.get("account_id")

    conn = get_db()

    try:
        with conn.cursor() as cur:

            # GET: Find the availability window being edited
            if request.method == "GET":
                original_date = request.args.get("Date")
                original_start = request.args.get("Start_Time")

                if not original_date or not original_start:
                    flash("Please select an availability window to edit.")
                    return redirect("/add_availability")

                try:
                    original_date = date.fromisoformat(original_date)
                    original_start = time.fromisoformat(original_start)
                except ValueError:
                    flash("Invalid availability window.")
                    return redirect("/add_availability")

                cur.execute("""
                    SELECT Date, Start_Time, End_Time
                    FROM Availability_Window
                    WHERE Sitter_ID = %s
                      AND Date = %s
                      AND Start_Time = %s
                """, (sitter_id, original_date, original_start))

                window = cur.fetchone()

                if not window:
                    flash("Availability window not found.")
                    return redirect("/add_availability")

                window["Start_Time"] = str(window["Start_Time"])[:5].zfill(5)
                window["End_Time"] = str(window["End_Time"])[:5].zfill(5)

                return render_template(
                    "edit_window.html",
                    window=window
                )

            # POST: Process the submitted changes
            try:
                original_date = date.fromisoformat(
                    request.form.get("Original_Date", "")
                )
                original_start = time.fromisoformat(
                    request.form.get("Original_Start_Time", "")
                )

                new_date = date.fromisoformat(
                    request.form.get("Date", "")
                )
                new_start = time.fromisoformat(
                    request.form.get("Start_Time", "")
                )
                new_end = time.fromisoformat(
                    request.form.get("End_Time", "")
                )

            except (ValueError, TypeError):
                flash("Please enter valid dates and times.")
                return redirect("/add_availability")

            if new_date < date.today():
                flash("The availability date cannot be in the past.")
                return redirect("/add_availability")

            if new_end <= new_start:
                flash("The end time must be after the start time.")
                return redirect("/add_availability")

            # Confirm the original window belongs to this sitter
            cur.execute("""
                SELECT Sitter_ID
                FROM Availability_Window
                WHERE Sitter_ID = %s
                  AND Date = %s
                  AND Start_Time = %s
            """, (sitter_id, original_date, original_start))

            if not cur.fetchone():
                flash("Availability window not found.")
                return redirect("/add_availability")

            # Check whether the new primary key already belongs to another window
            cur.execute("""
                SELECT Sitter_ID
                FROM Availability_Window
                WHERE Sitter_ID = %s
                  AND Date = %s
                  AND Start_Time = %s
                  AND NOT (Date = %s AND Start_Time = %s)
            """, (
                sitter_id,
                new_date,
                new_start,
                original_date,
                original_start
            ))

            if cur.fetchone():
                flash("Another availability window already has that date and start time.")
                return redirect("/add_availability")

            # Update the availability window
            cur.execute("""
                UPDATE Availability_Window
                SET Date = %s,
                    Start_Time = %s,
                    End_Time = %s
                WHERE Sitter_ID = %s
                  AND Date = %s
                  AND Start_Time = %s
            """, (
                new_date,
                new_start,
                new_end,
                sitter_id,
                original_date,
                original_start
            ))

        flash("Availability window updated successfully!")

    finally:
        conn.close()

    return redirect("/add_availability")


@availability_bp.route("/delete_window", methods=["POST"])
def delete_window():
    if session.get("account_type") != "Sitter":
        return redirect("/login")

    sitter_id = session.get("account_id")

    try:
        original_date = date.fromisoformat(
            request.form.get("Date", "").strip()
        )
        original_start = time.fromisoformat(
            request.form.get("Start_Time", "").strip()
        )
    except (ValueError, TypeError):
        flash("Invalid availability window.")
        return redirect("/add_availability")

    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM Availability_Window
                WHERE Sitter_ID = %s
                  AND Date = %s
                  AND Start_Time = %s
            """, (sitter_id, original_date, original_start))

            if cur.rowcount == 0:
                flash("Availability window not found.")
            else:
                flash("Availability window deleted successfully!")

    finally:
        conn.close()

    return redirect("/add_availability")



@availability_bp.route("/incoming_requests")
def incoming_requests():
    if session.get("account_type") != "Sitter":
        return redirect("/login")

    sitter_id = session.get("account_id")

    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    cr.Request_ID,
                    cr.Date_Requested,
                    cr.Start_Time,
                    cr.End_Time,
                    cr.Task_Notes,
                    cr.Status,
                    cr.Cost,
                    a.Fname,
                    a.Lname,
                    a.Address,
                    p.Pet_Name,
                    p.Pet_Breed,
                    p.Pet_Age
                FROM Customer_Requests cr
                JOIN Account a
                    ON cr.Customer_ID = a.Account_ID
                LEFT JOIN Request_Pet rp
                    ON cr.Request_ID = rp.Request_ID
                    AND cr.Customer_ID = rp.Customer_ID
                LEFT JOIN Pet p
                    ON rp.Customer_ID = p.Customer_ID
                    AND rp.Pet_Name = p.Pet_Name
                WHERE cr.Sitter_ID = %s
                ORDER BY cr.Date_Requested, cr.Start_Time
            """, (sitter_id,))

            rows = cur.fetchall()

            # Group pets belonging to the same request
            requests_by_id = {}

            for row in rows:
                request_id = row["Request_ID"]

                if request_id not in requests_by_id:
                    requests_by_id[request_id] = {
                        "Request_ID": request_id,
                        "Customer_Name": (
                            row["Fname"] + " " + row["Lname"]
                        ),
                        "Address": row["Address"],
                        "Date": row["Date_Requested"].strftime(
                            "%B %d, %Y"
                        ),
                        "Start_Time": format_time(row["Start_Time"]),
                        "End_Time": format_time(row["End_Time"]),
                        "Task_Notes": row["Task_Notes"],
                        "Status": row["Status"],
                        "Cost": row["Cost"],
                        "Pets": []
                    }

                if row["Pet_Name"]:
                    requests_by_id[request_id]["Pets"].append({
                        "Name": row["Pet_Name"],
                        "Breed": row["Pet_Breed"],
                        "Age": row["Pet_Age"]
                    })

            requests_list = list(requests_by_id.values())

    finally:
        conn.close()

    return render_template(
        "incoming_requests.html",
        requests=requests_list
    )


@availability_bp.route("/respond_request", methods=["POST"])
def respond_request():
    if session.get("account_type") != "Sitter":
        return redirect("/login")

    sitter_id = session.get("account_id")

    try:
        request_id = int(request.form.get("Request_ID", ""))
        new_status = request.form.get("Status", "")
    except (ValueError, TypeError):
        flash("Invalid request.")
        return redirect("/incoming_requests")

    if new_status not in ("Accepted", "Declined"):
        flash("Invalid response.")
        return redirect("/incoming_requests")

    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE Customer_Requests
                SET Status = %s
                WHERE Request_ID = %s
                  AND Sitter_ID = %s
                  AND Status = 'Pending'
            """, (new_status, request_id, sitter_id))

            if cur.rowcount == 0:
                flash("Request not found or it has already been answered.")
            else:
                flash(f"Request successfully {new_status.lower()}!")

    finally:
        conn.close()

    return redirect("/incoming_requests")
