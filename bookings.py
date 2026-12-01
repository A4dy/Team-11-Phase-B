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


#making sure I created this right
@bookings_bp.route("/my_requests")
def my_requests():
    if session.get("account_type") != "Customer":
        return redirect("/login")
    return "my_requests works"
