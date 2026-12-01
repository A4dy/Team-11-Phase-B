from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

pets_bp = Blueprint("pets", __name__)


@pets_bp.route("/my_pets")
def my_pets():
    if session.get("account_type") != "Customer":
        return redirect("/login")
    return "my_pets works"
