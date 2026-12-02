from datetime import date, time
from decimal import Decimal
import pymysql
from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

bookings_bp = Blueprint("bookings", __name__)

# ROUTES TO BUILD (customers only):
#   /request           Create: show the form, update data after user confirms
#   /my_requests       Read: this customer's requests, with the
#                      sitter's name and the pets on each one
#   /cancel_request    Update: set Status = 'Cancelled'
#remember Sitter_ID is required and cant be NULL
#remember to validate things, like making sure end times are after start times, and that the date isnt in the past
#you should use request_form.html and my_requests.html


@bookings_bp.route("/my_requests")
def my_requests():
    if session.get("account_type") != "Customer":
        return redirect("/login")

    customer_id = session.get("account_id")

    sql = """
        SELECT
            CR.Request_ID,
            CR.Date_Requested,
            CR.Start_Time,
            CR.End_Time,
            CR.Task_Notes,
            CR.Status,
            CR.Cost,
            A.Fname AS Sitter_Fname,
            A.Lname AS Sitter_Lname,
            RP.Pet_Name
        FROM Customer_Requests CR
        JOIN Account A
            ON CR.Sitter_ID = A.Account_ID
        LEFT JOIN Request_Pet RP
            ON CR.Request_ID = RP.Request_ID
            AND CR.Customer_ID = RP.Customer_ID
        WHERE CR.Customer_ID = %s
        ORDER BY CR.Date_Requested DESC, CR.Start_Time
    """

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (customer_id,))
            rows = cur.fetchall()
    finally:
        conn.close()

    requests_by_id = {}

    for row in rows:
        request_id = row["Request_ID"]

        if request_id not in requests_by_id:
            requests_by_id[request_id] = {
                "Request_ID": request_id,
                "Date_Requested": row["Date_Requested"],
                "Start_Time": row["Start_Time"],
                "End_Time": row["End_Time"],
                "Task_Notes": row["Task_Notes"],
                "Status": row["Status"],
                "Cost": row["Cost"],
                "Sitter_Name": (
                    row["Sitter_Fname"] + " " + row["Sitter_Lname"]
                ),
                "Pets": []
            }

        if row["Pet_Name"] is not None:
            requests_by_id[request_id]["Pets"].append(
                row["Pet_Name"]
            )

    return render_template(
        "my_requests.html",
        requests=list(requests_by_id.values())
    )


def show_form(customer_id, form=None, cost=None):
    # Shows the request form. "form" is what the user already typed
    # (so it is not lost) and "cost" is the calculated cost, if any.
    if form is None:
        form = {}

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    S.Sitter_Account_ID AS Sitter_ID,
                    A.Fname,
                    A.Lname,
                    S.Star_Rating
                FROM Sitter_Account S
                JOIN Account A
                    ON S.Sitter_Account_ID = A.Account_ID
                ORDER BY A.Fname, A.Lname
            """)
            sitters = cur.fetchall()

            cur.execute("""
                SELECT Pet_Name, Pet_Age, Pet_Breed
                FROM Pet
                WHERE Customer_ID = %s
                ORDER BY Pet_Name
            """, (customer_id,))
            pets = cur.fetchall()
    finally:
        conn.close()

    selected_pets = form.getlist("Pet_Name") if hasattr(form, "getlist") else []

    return render_template(
        "request_form.html",
        sitters=sitters,
        pets=pets,
        form=form,
        selected_pets=selected_pets,
        cost=cost
    )


@bookings_bp.route("/request", methods=["GET", "POST"])
def request_form():
    if session.get("account_type") != "Customer":
        return redirect("/login")

    customer_id = session.get("account_id")

    # Display the form
    if request.method == "GET":
        return show_form(customer_id)

    # Process the submitted form
    try:
        sitter_id = int(request.form.get("Sitter_ID", ""))
        requested_date = date.fromisoformat(
            request.form.get("Date_Requested", "")
        )
        start_time = time.fromisoformat(
            request.form.get("Start_Time", "")
        )
        end_time = time.fromisoformat(
            request.form.get("End_Time", "")
        )
    except (ValueError, TypeError):
        flash("Please enter a valid sitter, date, and time.")
        return redirect("/request")

    pet_names = request.form.getlist("Pet_Name")
    task_notes = request.form.get("Task_Notes", "").strip()

    # Check the date
    if requested_date < date.today():
        flash("The requested date cannot be in the past.")
        return redirect("/request")

    # Check the time range
    if end_time <= start_time:
        flash("The end time must be after the start time.")
        return redirect("/request")

    # At least one pet must be selected
    if not pet_names:
        flash("Please select at least one pet.")
        return redirect("/request")

    # Convert the requested times to seconds since midnight
    requested_start = (
        start_time.hour * 3600
        + start_time.minute * 60
        + start_time.second
    )

    requested_end = (
        end_time.hour * 3600
        + end_time.minute * 60
        + end_time.second
    )

    # Calculate the cost: $10 per hour per pet
    hours = Decimal(requested_end - requested_start) / Decimal(3600)
    cost = (hours * Decimal("10") * len(pet_names)).quantize(Decimal("0.01"))

    # The Cost column is DECIMAL(5,2), so it cannot be more than 999.99
    if cost > Decimal("999.99"):
        flash("That request costs more than $999.99. Shorten the time or select fewer pets.")
        return redirect("/request")

    # "Calculate Cost" button: show the cost on the form and stop here
    if request.form.get("action") == "calculate":
        return show_form(customer_id, request.form, cost)

    conn = get_db()
    try:
        with conn.cursor() as cur:
            # Make sure the selected sitter exists
            cur.execute("""
                SELECT Sitter_Account_ID
                FROM Sitter_Account
                WHERE Sitter_Account_ID = %s
            """, (sitter_id,))

            if cur.fetchone() is None:
                flash("The selected sitter does not exist.")
                return redirect("/request")

            # Make sure every selected pet belongs to this customer
            cur.execute("""
                SELECT Pet_Name
                FROM Pet
                WHERE Customer_ID = %s
            """, (customer_id,))

            owned_pets = {
                pet["Pet_Name"] for pet in cur.fetchall()
            }

            if not set(pet_names).issubset(owned_pets):
                flash("One or more selected pets are invalid.")
                return redirect("/request")

            # Get this sitter's availability windows for the requested date
            cur.execute("""
                SELECT
                    TIME_TO_SEC(Start_Time) AS Start_Seconds,
                    TIME_TO_SEC(End_Time) AS End_Seconds
                FROM Availability_Window
                WHERE Sitter_ID = %s
                  AND Date = %s
            """, (sitter_id, requested_date))

            windows = cur.fetchall()

    finally:
        conn.close()

    # The entire request must fit inside one availability window
    fits_availability = any(
        requested_start >= window["Start_Seconds"]
        and requested_end <= window["End_Seconds"]
        for window in windows
    )

    if not fits_availability:
        flash("The requested time must fit within one of the sitter's availability windows.")
        return redirect("/request")

    # Insert the request, then one Request_Pet row for each selected pet
    conn = get_db()
    try:
        conn.begin()
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO Customer_Requests
                    (Customer_ID, Sitter_ID, Start_Time, End_Time,
                     Date_Requested, Task_Notes, Status, Cost)
                VALUES (%s, %s, %s, %s, %s, %s, 'Pending', %s)
            """, (customer_id, sitter_id, start_time, end_time,
                  requested_date, task_notes or None, cost))

            request_id = cur.lastrowid

            for pet_name in pet_names:
                cur.execute("""
                    INSERT INTO Request_Pet (Request_ID, Customer_ID, Pet_Name)
                    VALUES (%s, %s, %s)
                """, (request_id, customer_id, pet_name))

        conn.commit()
    except pymysql.MySQLError:
        conn.rollback()
        flash("Database error. Your request was not saved.")
        return redirect("/request")
    finally:
        conn.close()

    flash("Request submitted! Total cost: $" + str(cost))
    return redirect("/my_requests")



@bookings_bp.route("/cancel_request", methods=["POST"])
def cancel_request():
    if session.get("account_type") != "Customer":
        return redirect("/login")

    customer_id = session.get("account_id")

    try:
        request_id = int(request.form.get("Request_ID", ""))
    except (ValueError, TypeError):
        flash("Invalid request.")
        return redirect("/my_requests")

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE Customer_Requests
                SET Status = 'Cancelled'
                WHERE Request_ID = %s
                  AND Customer_ID = %s
                  AND Status IN ('Pending', 'Accepted')
            """, (request_id, customer_id))

            if cur.rowcount == 1:
                flash("Request successfully cancelled.")
            else:
                flash("Request could not be cancelled. It may not exist or may already be completed.")
    finally:
        conn.close()

    return redirect("/my_requests")

