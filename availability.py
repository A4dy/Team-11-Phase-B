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

@availability_bp.route("/add_availability")
def add_availability():
    if session.get("account_type") != "Sitter":
        return redirect("/login")
    return "add_availability works"
