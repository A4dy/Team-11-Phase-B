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


@bookings_bp.route("/request", methods=["GET"])
def request_form():
    if session.get("account_type") != "Customer":
        return redirect("/login")

    customer_id = session.get("account_id")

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

    return render_template(
        "request_form.html",
        sitters=sitters,
        pets=pets
    )
