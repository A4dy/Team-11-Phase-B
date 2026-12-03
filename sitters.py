from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

sitters_bp = Blueprint("sitters", __name__)

# ROUTES TO BUILD (customers only):
#   /search_sitters            Read: the search page with filters
#   /sitter/<int:sitter_id>    Read: one sitter's profile and windows
#search form should not change data it should only look things up
#you should use search_sitters.html and view_sitter.html (someone needs to make that last one)



@sitters_bp.route("/search_sitters")
def search_sitters():
    if session.get("account_type") != "Customer":
        return redirect("/login")

    # Get search filters
    name = request.args.get("Name", "").strip()
    location = request.args.get("Location", "").strip()
    min_rating = request.args.get("Min_Rating", "0")
    search_date = request.args.get("Date", "").strip()

    # Validate minimum rating
    try:
        min_rating = float(min_rating)
        if not 0 <= min_rating <= 5:
            min_rating = 0
    except ValueError:
        min_rating = 0

    # Build the SQL query
    sql = """
        SELECT
            A.Account_ID,
            A.Fname,
            A.Lname,
            A.Address,
            SA.Star_Rating,
            AW.Date,
            AW.Start_Time,
            AW.End_Time
        FROM Sitter_Account SA
        JOIN Account A
            ON SA.Sitter_Account_ID = A.Account_ID
        LEFT JOIN Availability_Window AW
            ON SA.Sitter_Account_ID = AW.Sitter_ID
        WHERE SA.Star_Rating >= ?
    """

    params = [min_rating]

    if name:
        sql += " AND (A.Fname LIKE ? OR A.Lname LIKE ?)"
        params.extend([f"%{name}%", f"%{name}%"])

    if location:
        sql += " AND A.Address LIKE ?"
        params.append(f"%{location}%")

    if search_date:
        sql += """
            AND EXISTS (
                SELECT 1
                FROM Availability_Window AW2
                WHERE AW2.Sitter_ID = SA.Sitter_Account_ID
                AND AW2.Date = ?
            )
        """
        params.append(search_date)

    sql += """
        ORDER BY A.Lname, A.Fname, AW.Date, AW.Start_Time
    """

    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("PREPARE sitter_search FROM %s", (sql,))
            try:
                # MySQL EXECUTE takes one session variable per placeholder.
                variables = [f"@search_arg_{i}" for i in range(len(params))]
                assignments = ", ".join(variable + " = %s" for variable in variables)
                cur.execute("SET " + assignments, params)
                cur.execute("EXECUTE sitter_search USING " + ", ".join(variables))
                rows = cur.fetchall()
            finally:
                cur.execute("DEALLOCATE PREPARE sitter_search")
    finally:
        conn.close()

    # Group availability windows under each sitter
    sitters = {}

    for row in rows:
        sitter_id = row["Account_ID"]

        if sitter_id not in sitters:
            sitters[sitter_id] = {
                "Sitter_ID": sitter_id,
                "Fname": row["Fname"],
                "Lname": row["Lname"],
                "Address": row["Address"],
                "Star_Rating": row["Star_Rating"],
                "Availability": []
            }

        if row["Date"] is not None:
            sitters[sitter_id]["Availability"].append({
                "Date": row["Date"],
                "Start_Time": row["Start_Time"],
                "End_Time": row["End_Time"]
            })

    return render_template(
        "search_sitters.html",
        sitters=list(sitters.values()),
        name=name,
        location=location,
        min_rating=min_rating,
        search_date=search_date
    )


@sitters_bp.route("/sitter/<int:sitter_id>")
def view_sitter(sitter_id):
    if session.get("account_type") != "Customer":
        return redirect("/login")

    sql = """
        SELECT
            A.Account_ID,
            A.Fname,
            A.Lname,
            A.Address,
            A.Phone_Number,
            SA.Star_Rating
        FROM Sitter_Account SA
        JOIN Account A
            ON SA.Sitter_Account_ID = A.Account_ID
        WHERE SA.Sitter_Account_ID = %s
    """

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (sitter_id,))
            sitter = cur.fetchone()

            if sitter is None:
                return "Sitter not found", 404

            cur.execute("""
                SELECT Date, Start_Time, End_Time
                FROM Availability_Window
                WHERE Sitter_ID = %s
                ORDER BY Date, Start_Time
            """, (sitter_id,))

            availability = cur.fetchall()

    finally:
        conn.close()

    return render_template(
        "view_sitter.html",
        sitter=sitter,
        availability=availability
    )