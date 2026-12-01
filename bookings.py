from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

bookings_bp = Blueprint("bookings", __name__)


@bookings_bp.route("/my_requests")
def my_requests():
    if session.get("account_type") != "Customer":
        return redirect("/login")
    return "my_requests works"
