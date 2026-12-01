from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

sitters_bp = Blueprint("sitters", __name__)


@sitters_bp.route("/search_sitters")
def search_sitters():
    if session.get("account_type") != "Customer":
        return redirect("/login")
    return "search_sitters works"
