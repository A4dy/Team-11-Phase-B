from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

availability_bp = Blueprint("availability", __name__)


@availability_bp.route("/add_availability")
def add_availability():
    if session.get("account_type") != "Sitter":
        return redirect("/login")
    return "add_availability works"
